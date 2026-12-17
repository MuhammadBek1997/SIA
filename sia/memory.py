import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEMORY_PATH = ROOT / "data" / "memory.json"
MAX_LESSONS = 100


def _read() -> dict:
    if not MEMORY_PATH.exists() or not MEMORY_PATH.read_text(encoding="utf-8").strip():
        return {"lessons": []}
    data = json.loads(MEMORY_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {"lessons": []}
    lessons = data.get("lessons")
    if not isinstance(lessons, list):
        lessons = []
    data["lessons"] = [str(item).strip() for item in lessons if str(item).strip()]
    return data


def _write(data: dict) -> None:
    MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    MEMORY_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def lessons() -> list[str]:
    return list(_read()["lessons"])


def remember(text: str) -> str:
    lesson = " ".join(text.split()).strip()
    if len(lesson) < 3:
        raise ValueError("Qoida juda qisqa.")
    data = _read()
    if lesson not in data["lessons"]:
        data["lessons"].append(lesson)
        data["lessons"] = data["lessons"][-MAX_LESSONS:]
        _write(data)
    return lesson


def forget(number: int) -> str:
    data = _read()
    items = data["lessons"]
    if number < 1 or number > len(items):
        raise ValueError("Bunday raqam yo'q.")
    removed = items.pop(number - 1)
    _write(data)
    return removed


def prompt_block() -> str:
    items = lessons()[-40:]
    if not items:
        return ""
    lines = "\n".join(f"- {item}" for item in items)
    return (
        "\nMuhammad o'rgatgan qoidalar. Ularga amal qil:\n"
        f"{lines}\n"
    )
