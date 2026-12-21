"""Logging for every S.I.A process: one file per process in data/logs, rotated at midnight.

Never log secrets, PINs, passwords, tokens or message texts of other people.
"""

import logging
import os
import sys
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
KEEP_DAYS = 30
_ready: set[str] = set()


def log_dir() -> Path:
    raw = os.environ.get("SIA_LOG_DIR", "").strip()
    return Path(raw) if raw else ROOT / "data" / "logs"


def setup_logging(process: str, console: bool = True, folder: Path | None = None) -> Path:
    """Send `sia.*` loggers to data/logs/sia-<process>.log. Console gets warnings when the
    process has its own terminal interface (console=False keeps the terminal clean)."""
    target = (folder or log_dir()) / f"sia-{process}.log"
    root = logging.getLogger("sia")
    if str(target) in _ready:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    level = os.environ.get("SIA_LOG_LEVEL", "INFO").strip().upper() or "INFO"
    root.setLevel(level)
    file_handler = TimedRotatingFileHandler(
        target, when="midnight", backupCount=KEEP_DAYS, encoding="utf-8"
    )
    file_handler.setFormatter(logging.Formatter(FORMAT))
    root.addHandler(file_handler)
    if console:
        stream = logging.StreamHandler(sys.stderr)
        stream.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        stream.setLevel(logging.INFO)
        root.addHandler(stream)
    _ready.add(str(target))
    return target


def mask_path(path: str) -> str:
    """Student links carry a login token: /s/<token> and /api/s/<token>/... are logged without it."""
    parts = path.split("?", 1)[0].split("/")
    for index, part in enumerate(parts[:-1]):
        if part == "s" and index + 1 < len(parts) and parts[index + 1]:
            parts[index + 1] = "***"
            break
    return "/".join(parts)
