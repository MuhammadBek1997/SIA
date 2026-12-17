import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTACTS_PATH = ROOT / "data" / "contacts.json"


def _read() -> dict[str, dict]:
    if not CONTACTS_PATH.exists() or not CONTACTS_PATH.read_text(encoding="utf-8").strip():
        return {}
    data = json.loads(CONTACTS_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {}
    return data


def _write(data: dict[str, dict]) -> None:
    CONTACTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONTACTS_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def upsert(user_id: int, name: str, username: str) -> dict:
    data = _read()
    key = str(user_id)
    current = data.get(key, {"auto": False})
    current["name"] = name or current.get("name") or key
    current["username"] = username or ""
    current["auto"] = bool(current.get("auto"))
    data[key] = current
    _write(data)
    return current


def people() -> list[tuple[int, dict]]:
    rows = []
    for key, item in _read().items():
        rows.append((int(key), item))
    return rows


def toggle(number: int) -> tuple[int, dict]:
    rows = people()
    if number < 1 or number > len(rows):
        raise ValueError("Bunday raqam yo'q.")
    user_id, item = rows[number - 1]
    item["auto"] = not bool(item.get("auto"))
    data = _read()
    data[str(user_id)] = item
    _write(data)
    return user_id, item


def format_people() -> str:
    rows = people()
    if not rows:
        return "Hali odam yo'q. Ular botga Start bosishi kerak."
    lines = []
    for index, (_, item) in enumerate(rows, start=1):
        mark = "avto" if item.get("auto") else "maslahat"
        username = f" @{item['username']}" if item.get("username") else ""
        lines.append(f"{index}. {item.get('name', '?')}{username} — {mark}")
    return "\n".join(lines)
