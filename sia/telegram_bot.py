import logging
import os
import threading
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

from sia.account import drain_inbox, enqueue_reply, is_ready, start_watcher
from sia.character import decide
from sia.chat import complete, make_client, office_turn, similar_reply
from sia.contacts import format_people, people, toggle, upsert
from sia.core.log import setup_logging
from sia.memory import forget, lessons, remember
from sia.nazorat import (
    OFFLINE,
    NazoratClient,
    NazoratError,
    apply_control,
    camera_decision,
    class_report,
    owner_control,
    watch_unlock,
)
from sia.replies import UNKNOWN, ReplyBook, Target, resolve_target
from sia.standing import (
    clear_all,
    clear_person,
    format_unread,
    load_sender,
    parse_choice,
    parse_order,
    parse_stop_number,
    plain_phrase,
    rule_for,
    save_sender,
    set_default,
    set_person,
)

log = logging.getLogger("sia.bot")
ROOT = Path(__file__).resolve().parents[1]
OWNER_PATH = ROOT / "data" / "owner.txt"
OFFSET_PATH = ROOT / "data" / "telegram_offset.txt"
HELP = (
    "S.I.A. tayyor.\n"
    "O'rgatish: eslab qol: javoblar qisqa bo'lsin\n"
    "Qoidalar: /qoidalar\n"
    "O'chirish: /unut 1\n"
    "Odamlar: /odamlar\n"
    "Avtojavob: /avto 1\n"
    "Hammaga xabar: /xabar matn, keyin /yubor\n"
    "Hisobingdan javob: xabar ustiga reply qilib /yoz matn\n"
    "Suhbatni tozalash: /reset\n"
    "Sinf holati: /sinf\n"
    "Blok: /blok 5 1\n"
    "Ochish: /och 5 yoki /och hammasi"
)


def _token() -> str:
    value = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not value:
        raise RuntimeError("TELEGRAM_BOT_TOKEN topilmadi. Uni .env fayliga yozing.")
    return value


def _api(method: str) -> str:
    return f"https://api.telegram.org/bot{_token()}/{method}"


def _call(http: httpx.Client, method: str, **payload):
    try:
        response = http.post(_api(method), json=payload)
    except httpx.HTTPError as exc:
        raise RuntimeError(f"Telegramga ulanib bo'lmadi ({type(exc).__name__})") from None
    if response.status_code >= 400:
        raise RuntimeError(f"Telegram {response.status_code} qaytardi.")
    body = response.json()
    if not body.get("ok"):
        raise RuntimeError(body.get("description") or "Telegram xatosi")
    return body.get("result")


def _owner_id() -> int | None:
    raw = os.environ.get("TELEGRAM_OWNER_ID", "").strip()
    if raw:
        return int(raw)
    if OWNER_PATH.exists():
        saved = OWNER_PATH.read_text(encoding="utf-8").strip()
        if saved:
            return int(saved)
    return None


def _load_offset() -> int:
    if not OFFSET_PATH.exists():
        return 0
    raw = OFFSET_PATH.read_text(encoding="utf-8").strip()
    return int(raw) if raw else 0


def _save_offset(offset: int) -> None:
    OFFSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    OFFSET_PATH.write_text(str(offset), encoding="utf-8")


def _lesson_text(text: str) -> str | None:
    lowered = text.lower()
    for prefix in ("/esla", "eslab qol:", "eslab qol", "esla:"):
        if lowered.startswith(prefix):
            return text[len(prefix) :].strip(" :")
    return None


def _send(http: httpx.Client, chat_id: int, text: str) -> list[int]:
    """Send text in pieces. Returns the message ids, so replies to them can be traced back."""
    chunk = text.strip() or "Bo'sh javob."
    ids: list[int] = []
    for start in range(0, len(chunk), 4000):
        result = _call(http, "sendMessage", chat_id=chat_id, text=chunk[start : start + 4000])
        if isinstance(result, dict) and isinstance(result.get("message_id"), int):
            ids.append(result["message_id"])
    return ids


def _person_name(user: dict) -> str:
    parts = [user.get("first_name") or "", user.get("last_name") or ""]
    name = " ".join(part for part in parts if part).strip()
    return name or user.get("username") or str(user.get("id"))


def _handle_client(
    http: httpx.Client,
    gemini,
    histories: dict[int, list[dict[str, str]]],
    owner: int,
    user: dict,
    text: str,
    book: ReplyBook,
) -> None:
    user_id = int(user["id"])
    name = _person_name(user)
    username = user.get("username") or ""
    contact = upsert(user_id, name, username)
    target = Target(user_id, name, "bot")
    label = f"@{username}" if username else name
    command = text.split(maxsplit=1)[0].split("@", 1)[0].lower()
    if command in {"/sinf", "/blok", "/och"}:
        _send(http, user_id, "Bu buyruq faqat o'qituvchi uchun.")
        return
    if command in {"/start", "/help"}:
        _send(http, user_id, "Yozing. Xabaringiz yetkaziladi.")
        book.remember(_send(http, owner, f"Yangi odam: {name} ({label}). Avtojavob o'chiq."), target)
        return
    log.info("Mijoz xabari: id=%s", user_id)
    history = histories.setdefault(user_id, [])
    history.append({"role": "user", "content": text})
    _call(http, "sendChatAction", chat_id=owner, action="typing")
    try:
        advice, reply = office_turn(gemini, history, bool(contact.get("auto")))
    except Exception:
        log.exception("Mijozga maslahat olinmadi (id=%s)", user_id)
        history.pop()
        book.remember(_send(http, owner, f"{name}: {text}\n\nMaslahat olinmadi. Yana urinib ko'ring."), target)
        return
    note = f"{name} ({label}):\n{text}\n\nMaslahat: {advice}"
    if reply:
        try:
            _send(http, user_id, reply)
        except RuntimeError as exc:
            log.warning("Mijozga javob yuborilmadi (id=%s): %s", user_id, exc)
            history.pop()
            book.remember(_send(http, owner, note + "\n\nJavob yuborilmadi."), target)
            return
        history.append({"role": "assistant", "content": reply})
        note += f"\n\nJavob yuborildi: {reply}"
    book.remember(_send(http, owner, note), target)


def main() -> None:
    load_dotenv()
    setup_logging("bot")
    try:
        _run()
    except KeyboardInterrupt:
        log.info("Bot to'xtatildi (Ctrl+C).")
    except Exception:
        log.exception("Bot xato bilan to'xtadi.")
        raise


def _run() -> None:
    gemini = make_client()
    histories: dict[int, list[dict[str, str]]] = {}
    pending: dict[str, str] = {}
    offset = _load_offset()
    with httpx.Client(timeout=60) as http:
        me = _call(http, "getMe")
        _call(http, "deleteWebhook", drop_pending_updates=False)
        log.info("S.I.A. Telegramda: @%s. To'xtatish: Ctrl+C", me.get("username"))
        log.info(start_watcher())
        if _owner_id() is None:
            log.warning("TELEGRAM_OWNER_ID yozilmagan. Bot hech kimni ega deb tanimaydi.")
        last_sender: dict[str, int | str] = load_sender()
        open_list: list[dict] = []
        book = ReplyBook()
        notes: list[tuple[int, str, list | None]] = []
        notes_lock = threading.Lock()

        def _tell(chat: int, text: str, keyboard: list | None = None) -> None:
            with notes_lock:
                notes.append((chat, text, keyboard))

        while True:
            with notes_lock:
                pending_notes = notes[:]
                notes.clear()
            for note_chat, note_text, note_keys in pending_notes:
                if note_keys:
                    _call(
                        http,
                        "sendMessage",
                        chat_id=note_chat,
                        text=note_text,
                        reply_markup={"inline_keyboard": note_keys},
                    )
                else:
                    _send(http, note_chat, note_text)
            owner_now = _owner_id()
            if owner_now is not None:
                for item in drain_inbox():
                    if item["kind"] == "status":
                        log.info("Hisob: %s", item["text"])
                        _send(http, owner_now, item["text"])
                        continue
                    if item["kind"] == "unread":
                        open_list[:] = list(item.get("items") or [])
                        if open_list:
                            last_sender["id"] = open_list[0]["user_id"]
                            last_sender["name"] = open_list[0]["name"]
                            save_sender(int(open_list[0]["user_id"]), str(open_list[0]["name"]))
                        sent_ids = _send(http, owner_now, format_unread(open_list))
                        if len(open_list) == 1:
                            only = open_list[0]
                            book.remember(sent_ids, Target(int(only["user_id"]), str(only["name"])))
                        continue
                    last_sender["id"] = item["user_id"]
                    last_sender["name"] = item["name"]
                    save_sender(int(item["user_id"]), str(item["name"]))
                    found = False
                    for row in open_list:
                        if int(row["user_id"]) == int(item["user_id"]):
                            row["text"] = item["text"]
                            row["name"] = item["name"]
                            found = True
                            break
                    if not found:
                        open_list.append(
                            {
                                "user_id": item["user_id"],
                                "name": item["name"],
                                "username": item.get("username") or "",
                                "text": item["text"],
                            }
                        )
                    log.info("Hisobga xabar keldi: id=%s", item["user_id"])
                    standing, mode = rule_for(int(item["user_id"]))
                    sent_text = ""
                    action, line = decide(int(item["user_id"]), item["text"])
                    if action in {"send", "stop"} and is_ready():
                        sent_text = line
                        enqueue_reply(int(item["user_id"]), sent_text)
                        if action == "stop":
                            clear_person(int(item["user_id"]))
                    elif standing and is_ready():
                        sent_text = standing
                        if mode == "similar":
                            try:
                                sent_text = similar_reply(gemini, standing, item["text"])
                            except Exception:
                                log.exception("O'xshash javob yasalmadi, aynan matn ketadi")
                                sent_text = standing
                        enqueue_reply(int(item["user_id"]), sent_text)
                    note = f"Yangi xabar: {item['name']}\n\n" + format_unread(open_list)
                    if sent_text:
                        log.info("Avtojavob yuborildi: id=%s", item["user_id"])
                        note += f"\n\n{item['name']} ga yubordim: {sent_text}"
                    if action == "stop":
                        note += "\nTinimsiz yozgani uchun to'xtadim."
                    book.remember(
                        _send(http, owner_now, note),
                        Target(int(item["user_id"]), str(item["name"])),
                    )
            updates = _call(http, "getUpdates", offset=offset, timeout=5)
            for update in updates or []:
                offset = update["update_id"] + 1
                _save_offset(offset)
                callback = update.get("callback_query")
                if isinstance(callback, dict):
                    sender = callback.get("from") or {}
                    sender_id = int(sender.get("id") or 0)
                    owner_btn = _owner_id()
                    decision = camera_decision(
                        str(callback.get("data") or ""), owner_btn is not None and sender_id == owner_btn
                    )
                    _call(
                        http,
                        "answerCallbackQuery",
                        callback_query_id=callback.get("id"),
                        text=decision["text"] or "Qabul qilindi",
                    )
                    if decision.get("lock") and owner_btn is not None:
                        try:
                            locked_text, watch = apply_control(
                                NazoratClient(),
                                {"action": "lock", "target": decision["ip"], "minutes": decision["minutes"]},
                            )
                        except NazoratError as exc:
                            log.warning("Kamera tugmasi: Node javob bermadi")
                            _send(http, owner_btn, str(exc))
                        else:
                            log.info("Kamera tugmasi: %s", locked_text)
                            _send(http, owner_btn, locked_text)
                            if watch:
                                watch_unlock(
                                    NazoratClient(),
                                    str(watch["ip"]),
                                    float(watch["minutes"]),
                                    lambda note, chat=owner_btn: _tell(chat, note),
                                )
                    elif decision.get("text") and owner_btn is not None and sender_id == owner_btn:
                        if decision.get("ip"):
                            try:
                                NazoratClient().deny(str(decision["ip"]))
                            except NazoratError:
                                log.warning("Kamera tugmasi (rad): Node javob bermadi")
                                _send(http, owner_btn, OFFLINE)
                                continue
                        _send(http, owner_btn, str(decision["text"]))
                    continue
                message = update.get("message") or {}
                chat = message.get("chat") or {}
                user = message.get("from") or {}
                if chat.get("type") != "private" or "id" not in user:
                    continue
                user_id = int(user["id"])
                chat_id = int(chat["id"])
                owner = _owner_id()
                if owner is None:
                    _send(
                        http,
                        chat_id,
                        "Bot hali sozlanmagan. Egasi o'z ID sini .env dagi "
                        f"TELEGRAM_OWNER_ID ga yozadi. Sizning ID: {user_id}",
                    )
                    continue
                text = (message.get("text") or "").strip()
                if not text:
                    _send(http, chat_id, "Hozircha faqat matn. Ovozli xabar keyinroq.")
                    continue
                if user_id != owner:
                    _handle_client(http, gemini, histories, owner, user, text, book)
                    continue
                history = histories.setdefault(chat_id, [])
                command = text.split(maxsplit=1)[0].split("@", 1)[0].lower()
                if command.startswith("/"):
                    log.info("Ega buyrug'i: %s", command)
                if command in {"/start", "/help"}:
                    _send(http, chat_id, HELP)
                    continue
                if command == "/sinf":
                    _send(http, chat_id, class_report())
                    continue
                if command in {"/blok", "/och"}:
                    parsed = owner_control(text)
                    if parsed is None:
                        continue
                    if parsed.get("error"):
                        _send(http, chat_id, str(parsed["error"]))
                        continue
                    try:
                        message, watch = apply_control(NazoratClient(), parsed)
                    except NazoratError as exc:
                        log.warning("%s: Node javob bermadi", command)
                        _send(http, chat_id, str(exc))
                        continue
                    log.info("%s: %s", command, message)
                    _send(http, chat_id, message)
                    if watch:
                        watch_unlock(
                            NazoratClient(),
                            str(watch["ip"]),
                            float(watch["minutes"]),
                            lambda note, chat=chat_id: _tell(chat, note),
                        )
                    continue
                if command == "/odamlar":
                    _send(http, chat_id, format_people())
                    continue
                if command == "/avto":
                    rest = text.split(maxsplit=1)[1] if " " in text else ""
                    try:
                        _, item = toggle(int(rest))
                    except (ValueError, IndexError):
                        _send(http, chat_id, "Raqam kerak. Avval /odamlar, keyin /avto 1")
                    else:
                        state = "yoqildi" if item.get("auto") else "o'chirildi"
                        _send(http, chat_id, f"{item.get('name')}: avtojavob {state}.")
                    continue
                if command == "/xabar":
                    body = text.split(maxsplit=1)[1].strip() if " " in text else ""
                    if not body:
                        _send(http, chat_id, "Matn kerak. Masalan: /xabar Ertaga soat 9 da yig'ilish.")
                        continue
                    count = len(people())
                    if count == 0:
                        _send(http, chat_id, "Hali odam yo'q. Ular botga Start bosishi kerak.")
                        continue
                    pending["text"] = body
                    _send(http, chat_id, f"{count} kishiga yuboraman.\n\n{body}\n\nTasdiq: /yubor\nBekor: /bekor")
                    continue
                if command == "/bekor":
                    pending.pop("text", None)
                    _send(http, chat_id, "Yuborish bekor qilindi.")
                    continue
                if command == "/yubor":
                    body = pending.pop("text", "")
                    if not body:
                        _send(http, chat_id, "Tayyor xabar yo'q. Avval /xabar matn.")
                        continue
                    sent = 0
                    failed = []
                    for person_id, item in people():
                        try:
                            _send(http, person_id, body)
                            sent += 1
                        except RuntimeError as exc:
                            log.warning("/yubor: id=%s ga yetmadi: %s", person_id, exc)
                            failed.append(item.get("name") or str(person_id))
                        time.sleep(0.05)
                    report = f"Yuborildi: {sent}."
                    if failed:
                        report += " Yetmadi: " + ", ".join(failed)
                    _send(http, chat_id, report)
                    continue
                if command == "/yoz":
                    body = text.split(maxsplit=1)[1].strip() if " " in text else ""
                    replied = (message.get("reply_to_message") or {}).get("message_id")
                    target = resolve_target(book, replied, open_list)
                    if isinstance(target, str):
                        _send(http, chat_id, target)
                        continue
                    if not body:
                        _send(http, chat_id, "Matn kerak: xabar ustiga reply qilib /yoz matn")
                        continue
                    if target.route == "bot":
                        try:
                            _send(http, target.user_id, body)
                        except RuntimeError as exc:
                            log.warning("/yoz bot orqali yetmadi: id=%s: %s", target.user_id, exc)
                            _send(http, chat_id, f"{target.name} ga yetmadi.")
                            continue
                        log.info("/yoz bot orqali: id=%s", target.user_id)
                        _send(http, chat_id, f"{target.name} ga bot orqali yubordim.")
                        continue
                    if not is_ready():
                        _send(http, chat_id, "Hisob hali ulanmagan. Avval bir marta login qilinadi.")
                        continue
                    enqueue_reply(target.user_id, body)
                    log.info("/yoz hisob orqali: id=%s", target.user_id)
                    _send(http, chat_id, f"{target.name} ga yubordim. Xabar o'qilgan qilinmadi.")
                    continue
                if command == "/reset":
                    histories[chat_id] = []
                    _send(http, chat_id, "Suhbat tozalandi.")
                    continue
                if command == "/qoidalar":
                    items = lessons()
                    if not items:
                        _send(http, chat_id, "Hali qoida yo'q. Masalan: eslab qol: javoblar qisqa bo'lsin")
                    else:
                        lines = "\n".join(f"{i}. {item}" for i, item in enumerate(items, start=1))
                        _send(http, chat_id, lines)
                    continue
                if command == "/unut":
                    rest = text.split(maxsplit=1)[1] if " " in text else ""
                    try:
                        removed = forget(int(rest))
                    except (ValueError, IndexError):
                        _send(http, chat_id, "Raqam kerak. Masalan: /unut 1")
                    else:
                        _send(http, chat_id, f"O'chirildi: {removed}")
                    continue
                stop_number = parse_stop_number(text)
                if stop_number is not None:
                    if stop_number < 1 or stop_number > len(open_list):
                        _send(http, chat_id, format_unread(open_list))
                        continue
                    person = open_list[stop_number - 1]
                    clear_person(int(person["user_id"]))
                    _send(http, chat_id, f"{person['name']} ga avtojavob to'xtadi.")
                    continue
                choice = parse_choice(text)
                if choice is not None:
                    number, phrase, mode = choice
                    if number < 1 or number > len(open_list):
                        _send(http, chat_id, format_unread(open_list))
                        continue
                    person = open_list[number - 1]
                    if not is_ready():
                        _send(http, chat_id, "Hisob hali ulanmagan.")
                        continue
                    outgoing = phrase
                    if mode == "similar":
                        try:
                            outgoing = similar_reply(gemini, phrase, str(person.get("text") or ""))
                        except Exception:
                            log.exception("O'xshash javob yasalmadi, aynan matn ketadi")
                            outgoing = phrase
                    if mode != "once":
                        set_person(int(person["user_id"]), phrase, mode)
                    enqueue_reply(int(person["user_id"]), outgoing)
                    if mode == "exact":
                        follow = "Endi har safar aynan shu matn ketadi."
                    elif mode == "similar":
                        follow = "Endi shu ma'noda yozadi, so'zlari o'zgarishi mumkin."
                    else:
                        follow = "Bu safar yuborildi."
                    _send(
                        http,
                        chat_id,
                        f"{person['name']} ga yubordim: {outgoing}\n{follow}\nTo'xtatish: {number} ni to'xtat",
                    )
                    continue
                order = parse_order(text)
                if order is not None:
                    kind, phrase = order
                    replied = (message.get("reply_to_message") or {}).get("message_id")
                    target = last_sender.get("id")
                    target_name = str(last_sender.get("name") or "oxirgi odam")
                    if replied and kind not in {"stop_all", "all"}:
                        found = book.lookup(int(replied))
                        if found is None:
                            _send(http, chat_id, UNKNOWN)
                            continue
                        if found.route == "bot":
                            _send(http, chat_id, f"{found.name} botga yozgan. Javob: reply qilib /yoz matn")
                            continue
                        target, target_name = found.user_id, found.name
                    if kind == "stop_all":
                        clear_all()
                        _send(http, chat_id, "Avtojavob to'xtadi. Hech kimga o'zim yozmayman.")
                        continue
                    if kind == "stop":
                        if target:
                            clear_person(int(target))
                        else:
                            clear_all()
                        _send(http, chat_id, "Bu odamga avtojavob to'xtadi.")
                        continue
                    if kind == "all":
                        set_default(phrase)
                        _send(
                            http,
                            chat_id,
                            f"Kim yozsa, sening nomingdan shuni yozaman: {phrase}\nTo'xtatish: hammasini to'xtat",
                        )
                        continue
                    if not target or not is_ready():
                        _send(http, chat_id, "Hali hech kim yozmagan. Kimdir yozgach, botga shunchaki bandman deb yoz.")
                        continue
                    set_person(int(target), phrase)
                    enqueue_reply(int(target), phrase)
                    _send(
                        http,
                        chat_id,
                        f"{target_name} ga yubordim: {phrase}\nKeyingi xabariga ham shuni yozaman. To'xtatish: to'xta",
                    )
                    continue
                short = plain_phrase(text)
                if short:
                    if len(open_list) == 1 and is_ready():
                        person = open_list[0]
                        enqueue_reply(int(person["user_id"]), short)
                        _send(http, chat_id, f"{person['name']} ga yubordim: {short}")
                        continue
                    _send(http, chat_id, format_unread(open_list))
                    continue
                lesson = _lesson_text(text)
                if lesson is not None:
                    if not lesson:
                        _send(http, chat_id, "Nimani eslab qolay? Masalan: eslab qol: javoblar qisqa bo'lsin")
                        continue
                    try:
                        saved = remember(lesson)
                    except ValueError:
                        _send(http, chat_id, "Qoida juda qisqa.")
                    else:
                        _send(http, chat_id, f"Eslab qoldim: {saved}")
                    continue
                history.append({"role": "user", "content": text})
                _call(http, "sendChatAction", chat_id=chat_id, action="typing")
                try:
                    answer = complete(gemini, history)
                except Exception:
                    log.exception("Modeldan javob olinmadi")
                    history.pop()
                    _send(http, chat_id, "Hozir javob olib bo'lmadi. Yana yozib ko'ring.")
                    continue
                history.append({"role": "assistant", "content": answer})
                _send(http, chat_id, answer)


if __name__ == "__main__":
    main()
