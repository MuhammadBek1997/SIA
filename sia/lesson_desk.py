"""Teacher terminal for the live class. Class talk stays on this computer."""

import logging
import threading
import time

from dotenv import load_dotenv

from sia.core.log import setup_logging
from sia.nazorat import (
    NazoratClient,
    NazoratError,
    camera_prompts,
    collect_events,
    load_hosts,
    watch_unlock,
)
from sia.store import connect

log = logging.getLogger("sia.desk")

_pending: list[dict[str, str]] = []
_pending_lock = threading.Lock()


def _status(client: NazoratClient) -> str:
    data = client.data()
    rows = data.get("rows")
    if not isinstance(rows, list):
        rows = []
    named = 0
    online = 0
    for row in rows:
        if not isinstance(row, dict):
            continue
        if str(row.get("name") or "").strip():
            named += 1
        if row.get("online") is True:
            online += 1
    config = data.get("config") if isinstance(data.get("config"), dict) else {}
    asking = "ochiq" if config.get("askNames") is True else "yopiq"
    return f"Ulangan: {online}. Ism yozgan: {named}. Ism so'rash: {asking}."


def _count(row: dict, key: str) -> int:
    conduct = row.get("conduct")
    if not isinstance(conduct, dict):
        return 0
    value = conduct.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return 0
    return int(value)


def _conduct(client: NazoratClient) -> str:
    data = client.data()
    rows = data.get("rows")
    if not isinstance(rows, list):
        rows = []
    lines: list[str] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        name = str(row.get("name") or "").strip()
        if not name:
            continue
        leave = _count(row, "leave")
        site = _count(row, "site")
        camera = _count(row, "camera")
        weak = _count(row, "weak")
        if leave + site + camera + weak == 0:
            continue
        seat = row.get("seat")
        place = f"{int(seat)}-o'rin" if isinstance(seat, int) and seat > 0 else "o'rin yo'q"
        lines.append(
            f"{name} ({place}): testdan chiqish {leave}, "
            f"YouTube {site}, kamerada bosh ko'rinmay qoldi {camera}, "
            f"bitta kamera {weak}."
        )
    if not lines:
        return "Hulq yozuvi yo'q."
    return "\n".join(lines)


def _answer(client: NazoratClient, yes: bool) -> str:
    with _pending_lock:
        if not _pending:
            return "So'rov yo'q."
        item = _pending.pop(0)
    if not yes:
        client.deny(item["ip"])
        log.info("Kamera so'rovi rad etildi: %s", item["ip"])
        return "Bloklanmadi."
    client.lock(item["ip"], 1.0)
    log.info("Kamera so'rovi: %s 1 daqiqa bloklandi", item["ip"])
    watch_unlock(client, item["ip"], 1.0, _say)
    return "1 daqiqa bloklandi. Vaqti tugagach o'zi ochiladi."


def _say(text: str) -> None:
    log.info("%s", text)
    print(text, flush=True)


def _watch(client: NazoratClient) -> None:
    hosts = load_hosts()
    if not hosts:
        log.warning("Kompyuterlar ro'yxati (hosts.json) topilmadi: o'rin raqamlari chiqmaydi")
    seen: set[tuple[str, int]] = set()
    while True:
        time.sleep(3)
        try:
            db = connect()
            try:
                lines = collect_events(client, hosts, db)
            finally:
                db.close()
        except (NazoratError, OSError) as exc:
            log.warning("Hodisalar olinmadi: %s", exc)
            lines = []
        for line in lines:
            log.info("Hodisa: %s", line)
            print("\n" + line, flush=True)
        try:
            prompts = camera_prompts(client.requests(), hosts, int(time.time() * 1000), seen)
        except NazoratError:
            continue
        except Exception:
            log.exception("Kamera so'rovlarini o'qishda xato")
            continue
        for prompt in prompts:
            ip = str(prompt.get("ip") or "")
            if not ip:
                continue
            with _pending_lock:
                _pending.append({"ip": ip})
            log.info("Kamera so'rovi: %s", prompt.get("text"))
            print("\n" + str(prompt.get("text") or "") + " ha yoki yo'q.", flush=True)


def _menu() -> None:
    print("1. Darsni boshlash", flush=True)
    print("2. Joy almashdi", flush=True)
    print("3. Holat", flush=True)
    print("4. Chiq", flush=True)
    print("5. Hulq", flush=True)


def main() -> None:
    load_dotenv()
    setup_logging("desk", console=False)
    log.info("Dars terminali ishga tushdi")
    client = NazoratClient()
    print("SIA dars terminali. Sinf haqida gap shu yerda. Raqamni yozing.", flush=True)
    print("Kamera so'rovi chiqsa: ha yoki yo'q.", flush=True)
    threading.Thread(target=_watch, args=(client,), name="lesson-watch", daemon=True).start()
    _menu()
    while True:
        try:
            line = " ".join(input("> ").split()).lower()
        except (EOFError, KeyboardInterrupt):
            print("", flush=True)
            break
        if line in {"ha", "yo'q", "yoq"}:
            try:
                print(_answer(client, line == "ha"), flush=True)
            except NazoratError:
                log.warning("Kamera javobi: Node javob bermadi")
                print("Nazorat serveri javob bermayapti.", flush=True)
            continue
        if line in {"", "4", "chiq", "exit"}:
            if line:
                break
            continue
        try:
            if line in {"1", "darsni boshlash", "darsni boshlaymiz", "boshladik darsni"}:
                client.start_class()
                log.info("Dars boshlandi")
                print(
                    "Tanishuv boshlandi. Qattiq nazorat yoqildi: oyna yopilsa ochiladi, YouTube bloklanadi.", flush=True
                )
            elif line in {"2", "joylar almashdi", "joy almashdi"}:
                moved = client.seats_moved()
                known = moved.get("known")
                log.info("Joy almashdi, eslab qolingan: %s", known)
                print(
                    f"Kameradan jimgina solishtiriladi. Almashgan bola o'z ishini ko'radi. Eslab qolingan: {known}.",
                    flush=True,
                )
            elif line in {"3", "holat"}:
                print(_status(client), flush=True)
            elif line in {"5", "hulq"}:
                print(_conduct(client), flush=True)
            else:
                print("Raqam yozing.", flush=True)
                _menu()
        except NazoratError:
            log.warning("Buyruq %r: Node javob bermadi", line)
            print("Nazorat serveri javob bermayapti.", flush=True)
    log.info("Dars terminali yopildi")


if __name__ == "__main__":
    main()
