import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data"
PATH = ROOT / "standing.json"
LAST_PATH = ROOT / "last_sender.json"


def _read() -> dict:
    if not PATH.exists() or not PATH.read_text(encoding="utf-8").strip():
        return {"default": "", "people": {}}
    data = json.loads(PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {"default": "", "people": {}}
    people = data.get("people")
    if not isinstance(people, dict):
        people = {}
    return {"default": str(data.get("default") or ""), "people": people}


def _write(data: dict) -> None:
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _entry(raw) -> dict:
    if isinstance(raw, str):
        return {"phrase": raw, "mode": "exact"}
    if isinstance(raw, dict):
        return {
            "phrase": str(raw.get("phrase") or ""),
            "mode": str(raw.get("mode") or "exact"),
        }
    return {"phrase": "", "mode": "exact"}


def rule_for(user_id: int) -> tuple[str, str]:
    data = _read()
    entry = _entry(data["people"].get(str(user_id)))
    if entry["phrase"]:
        return entry["phrase"], entry["mode"]
    if data["default"]:
        return str(data["default"]), "exact"
    return "", "exact"


def phrase_for(user_id: int) -> str:
    return rule_for(user_id)[0]


def set_person(user_id: int, phrase: str, mode: str = "exact") -> None:
    data = _read()
    data["people"][str(user_id)] = {"phrase": phrase, "mode": mode}
    _write(data)


def set_default(phrase: str) -> None:
    data = _read()
    data["default"] = phrase
    _write(data)


def clear_person(user_id: int) -> None:
    data = _read()
    data["people"].pop(str(user_id), None)
    _write(data)


def clear_all() -> None:
    _write({"default": "", "people": {}})


def save_sender(user_id: int, name: str) -> None:
    LAST_PATH.parent.mkdir(parents=True, exist_ok=True)
    LAST_PATH.write_text(
        json.dumps({"id": int(user_id), "name": name}, ensure_ascii=False),
        encoding="utf-8",
    )


def load_sender() -> dict[str, int | str]:
    if not LAST_PATH.exists():
        return {}
    data = json.loads(LAST_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "id" not in data:
        return {}
    return {"id": int(data["id"]), "name": str(data.get("name") or "")}


MARKERS = (
    "degan ma'noda yozib tur",
    "degan manoda yozib tur",
    "degan ma'nosida yozib tur",
    "deb yozib tur",
    "deb yozib yubor",
    "deb yozib ber",
    "deb yozvor",
    "deb yozgin",
    "deb yozib qo'y",
    "deb yozib qoy",
    "deb yoz",
)


def strip_send_marker(text: str) -> str:
    low = text.lower()
    for marker in MARKERS:
        at = low.find(marker)
        if at > 0:
            return text[:at].strip(" :\"'")
    return text.strip()


def parse_choice(text: str) -> tuple[int, str, str] | None:
    raw = " ".join(text.split())
    if "?" in raw:
        return None
    match = re.match(r"^(\d+)\s*ga\s+(.+)$", raw, re.IGNORECASE)
    if not match:
        return None
    lowered = raw.lower()
    if "ma'noda" in lowered or "manoda" in lowered or "ma'nosida" in lowered:
        mode = "similar"
    elif "doim" in lowered or "yozib tur" in lowered:
        mode = "exact"
    else:
        mode = "once"
    phrase = strip_send_marker(match.group(2))
    phrase = re.sub(r"^(doim|har doim)\s+", "", phrase, flags=re.IGNORECASE).strip()
    if not phrase:
        return None
    return int(match.group(1)), phrase, mode


def parse_stop_number(text: str) -> int | None:
    match = re.match(r"^(\d+)\s*ni\s+to'?xtat$", " ".join(text.split()), re.IGNORECASE)
    if not match:
        return None
    return int(match.group(1))


def format_unread(rows: list[dict]) -> str:
    if not rows:
        return "O'qilmagan shaxsiy xabar yo'q."
    lines = ["O'qilmagan xabarlar. Qaysiga nima deb yozay?"]
    for index, row in enumerate(rows, start=1):
        preview = " ".join(str(row.get("text") or "").split())
        if len(preview) > 80:
            preview = preview[:77] + "..."
        lines.append(f"{index}. {row.get('name', '?')}: {preview}")
    lines.append("Bir marta: 1 ga bandman deb yoz")
    lines.append("Doim bir xil: 1 ga doim bandman deb yoz")
    lines.append("Ma'nosi yaqin: 1 ga bandman degan ma'noda yozib tur")
    return "\n".join(lines)


def parse_order(text: str) -> tuple[str, str] | None:
    raw = " ".join(text.split())
    lowered = raw.lower()
    if "?" in raw or "nima bo" in lowered:
        return None
    if lowered in {"to'xta", "toxta", "yozma", "bas", "javob yozma"}:
        return ("stop", "")
    if lowered in {"hammasini to'xtat", "hammasini toxtat"}:
        return ("stop_all", "")
    everyone = lowered.startswith("hammaga ")
    body = raw[8:].strip() if everyone else raw
    low = body.lower()
    for marker in MARKERS:
        at = low.find(marker)
        if at > 0:
            phrase = body[:at].strip(" :\"'")
            if phrase:
                return ("all" if everyone else "person", phrase)
    return None


def plain_phrase(text: str) -> str | None:
    raw = " ".join(text.split())
    if not raw or raw.endswith("?") or raw.startswith("/"):
        return None
    if len(raw) > 40 or len(raw.split()) > 4:
        return None
    lower = raw.lower()
    if lower.startswith(("nima", "nega", "qanday", "qachon", "qayer")):
        return None
    return raw
