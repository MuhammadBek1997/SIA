import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".css", ".md", ".txt"}
BLOCKED_DIRS = {"node_modules", ".git", ".venv", "__pycache__", "dist", "build"}
MAX_BYTES = 60_000


def projects_root() -> Path:
    raw = os.environ.get("SIA_PROJECTS_ROOT", "").strip()
    return Path(raw).resolve() if raw else ROOT.parent


def read_lesson_file(relative: str, root: Path | None = None) -> tuple[str, str]:
    base = (root or projects_root()).resolve()
    cleaned = relative.strip().replace("\\", "/").lstrip("/")
    if not cleaned or cleaned.startswith(".."):
        raise ValueError("Fayl yo'li noto'g'ri.")
    path = (base / cleaned).resolve()
    if path != base and base not in path.parents:
        raise ValueError("Fayl loyihalar papkasidan tashqarida.")
    if any(part in BLOCKED_DIRS for part in path.parts):
        raise ValueError("Bu papka darsga olinmaydi.")
    if path.name.lower() == ".env" or path.suffix.lower() not in TEXT_SUFFIXES:
        raise ValueError("Bu fayl turi darsga olinmaydi.")
    if not path.is_file():
        raise ValueError("Fayl topilmadi.")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Fayl juda katta.")
    text = path.read_text(encoding="utf-8")
    lowered = text.lower()
    if "api_key=" in lowered or "begin private" in lowered or "telegram_bot_token" in lowered:
        raise ValueError("Faylda sir bor. Darsga nusxa olishdan oldin olib tashlang.")
    return path.name, text
