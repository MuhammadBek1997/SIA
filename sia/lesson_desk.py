"""Teacher terminal for the live class. Class talk stays on this computer."""

import json
import threading
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

from sia.nazorat import (
    NazoratClient,
    NazoratError,
    camera_prompts,
    collect_events,
    load_hosts,
    watch_unlock,
)
from sia.store import connect

BASE = "http://127.0.0.1:3010/api/admin/"
_pending: list[dict[str, str]] = []
_pending_lock = threading.Lock()


def _post(action: str) -> dict:
    req = Request(
        BASE + action,
        data=b"{}",
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(req, timeout=8) as res:
        body = json.loads(res.read().decode("utf-8"))
    if not isinstance(body, dict):
        raise RuntimeError("server")
    return body


def _get_data() -> dict:
    with urlopen(BASE + "data", timeout=8) as res:
        body = json.loads(res.read().decode("utf-8"))
    if not isinstance(body, dict):
        raise RuntimeError("server")
    return body


def _status() -> str:
    data = _get_data()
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


def _conduct() -> str:
    data = _get_data()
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


def _answer(yes: bool) -> str:
    with _pending_lock:
        if not _pending:
            return "So'rov yo'q."
        item = _pending.pop(0)
    client = NazoratClient()
    if not yes:
        client.deny(item["ip"])
        return "Bloklanmadi."
    client.lock(item["ip"], 1.0)
    watch_unlock(client, item["ip"], 1.0, lambda text: print(text, flush=True))
    return "1 daqiqa bloklandi. Vaqti tugagach o'zi ochiladi."


def _watch() -> None:
    client = NazoratClient()
    hosts = load_hosts()
    seen: set[tuple[str, int]] = set()
    while True:
        time.sleep(3)
        try:
            db = connect()
            try:
                lines = collect_events(client, hosts, db)
            finally:
                db.close()
        except (NazoratError, OSError):
            lines = []
        for line in lines:
            print("\n" + line, flush=True)
        try:
            prompts = camera_prompts(client.requests(), hosts, int(time.time() * 1000), seen)
        except NazoratError:
            continue
        for prompt in prompts:
            ip = str(prompt.get("ip") or "")
            if not ip:
                continue
            with _pending_lock:
                _pending.append({"ip": ip})
            print("\n" + str(prompt.get("text") or "") + " ha yoki yo'q.", flush=True)


def _menu() -> None:
    print("1. Darsni boshlash", flush=True)
    print("2. Joy almashdi", flush=True)
    print("3. Holat", flush=True)
    print("4. Chiq", flush=True)
    print("5. Hulq", flush=True)


def main() -> None:
    print("SIA dars terminali. Sinf haqida gap shu yerda. Raqamni yozing.", flush=True)
    print("Kamera so'rovi chiqsa: ha yoki yo'q.", flush=True)
    threading.Thread(target=_watch, name="lesson-watch", daemon=True).start()
    _menu()
    while True:
        try:
            line = " ".join(input("> ").split()).lower()
        except (EOFError, KeyboardInterrupt):
            print("", flush=True)
            break
        if line in {"ha", "yo'q", "yoq"}:
            try:
                print(_answer(line == "ha"), flush=True)
            except NazoratError:
                print("Nazorat serveri javob bermayapti.", flush=True)
            continue
        if line in {"", "4", "chiq", "exit"}:
            if line:
                break
            continue
        try:
            if line in {"1", "darsni boshlash", "darsni boshlaymiz", "boshladik darsni"}:
                _post("start-class")
                print("Tanishuv boshlandi. Qattiq nazorat yoqildi: oyna yopilsa ochiladi, YouTube bloklanadi.", flush=True)
            elif line in {"2", "joylar almashdi", "joy almashdi"}:
                moved = _post("seats-moved")
                known = moved.get("known")
                print(f"Kameradan jimgina solishtiriladi. Almashgan bola o'z ishini ko'radi. Eslab qolingan: {known}.", flush=True)
            elif line in {"3", "holat"}:
                print(_status(), flush=True)
            elif line in {"5", "hulq"}:
                print(_conduct(), flush=True)
            else:
                print("Raqam yozing.", flush=True)
                _menu()
        except (URLError, TimeoutError, RuntimeError, json.JSONDecodeError):
            print("Nazorat serveri javob bermayapti.", flush=True)


if __name__ == "__main__":
    main()