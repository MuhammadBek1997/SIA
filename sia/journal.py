import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOURNAL_PATH = ROOT / "data" / "lesson_journal.jsonl"
MAX_FIELD = 4000


def journal_path() -> Path:
    raw = os.environ.get("SIA_JOURNAL", "").strip()
    return Path(raw) if raw else JOURNAL_PATH


def record(
    *,
    topic: str,
    question: str,
    answer: str,
    error: str = "",
    path: Path | None = None,
) -> None:
    target = path or journal_path()
    row = {
        "at": datetime.now(timezone.utc).isoformat(),
        "topic": _clip(topic),
        "error": _clip(error),
        "question": _clip(question),
        "answer": _clip(answer),
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_rows(path: Path | None = None) -> list[dict[str, str]]:
    target = path or journal_path()
    if not target.exists():
        return []
    rows: list[dict[str, str]] = []
    for line in target.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        if isinstance(item, dict):
            rows.append({key: str(value) for key, value in item.items()})
    return rows


def _clip(value: str) -> str:
    text = " ".join(value.split())
    return text[:MAX_FIELD]
