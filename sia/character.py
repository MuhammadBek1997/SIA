import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "data" / "character.json"

MONEY = (
    "pul",
    "to'lov",
    "tolov",
    "qarz",
    "narx",
    "so'm",
    "som",
    "dollar",
    "o'tkaz",
    "otkaz",
    "karta",
    "naqd",
    "oylik",
    "perevod",
    "click",
    "payme",
)
WORK = ("ish", "iltimos", "yordam", "vazifa", "qilib ber", "kerak")
POSTPONE = ("Ertaga ko'ramiz.", "Indinga qoldiramiz.", "Ertaga gaplashamiz.")
ANNOYED = "O'zim yozaman dedimku."


def _read() -> dict:
    if not PATH.exists() or not PATH.read_text(encoding="utf-8").strip():
        return {}
    data = json.loads(PATH.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def _write(data: dict) -> None:
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def is_money(text: str) -> bool:
    low = text.lower().replace("’", "'")
    return any(word in low for word in MONEY)


def is_work(text: str) -> bool:
    if is_money(text):
        return False
    low = text.lower()
    return any(word in low for word in WORK)


def decide(user_id: int, text: str) -> tuple[str, str]:
    data = _read()
    key = str(user_id)
    person = data.get(key) if isinstance(data.get(key), dict) else {}
    if person.get("silent"):
        return "none", ""
    if is_money(text):
        person["n"] = 0
        person["asked"] = False
        data[key] = person
        _write(data)
        return "send", POSTPONE[len(text) % len(POSTPONE)]
    person["n"] = int(person.get("n") or 0) + 1
    if person["n"] >= 3:
        person["silent"] = True
        person["n"] = 0
        data[key] = person
        _write(data)
        return "stop", ANNOYED
    if is_work(text) and not person.get("asked"):
        person["asked"] = True
        data[key] = person
        _write(data)
        return "send", "Nima gap?"
    data[key] = person
    _write(data)
    return "none", ""
