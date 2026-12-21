import hashlib
import hmac
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def db_path() -> Path:
    raw = os.environ.get("SIA_DB", "").strip()
    return Path(raw) if raw else ROOT / "data" / "classroom.db"


def connect(path: Path | None = None) -> sqlite3.Connection:
    target = path or db_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    _migrate(conn)
    return conn


def _migrate(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            topic TEXT NOT NULL,
            task TEXT NOT NULL,
            filename TEXT NOT NULL,
            starter TEXT NOT NULL,
            allow_solution INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            token TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY,
            node_id INTEGER NOT NULL UNIQUE,
            at TEXT NOT NULL,
            kind TEXT NOT NULL,
            ip TEXT NOT NULL,
            student_name TEXT NOT NULL,
            detail TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS work (
            student_id INTEGER NOT NULL,
            lesson_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            proposal TEXT,
            guide TEXT NOT NULL DEFAULT '',
            help_count INTEGER NOT NULL DEFAULT 0,
            last_error TEXT NOT NULL DEFAULT '',
            last_question TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL,
            PRIMARY KEY (student_id, lesson_id),
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (lesson_id) REFERENCES lessons(id)
        );
        CREATE TABLE IF NOT EXISTS quiz_answers (
            id INTEGER PRIMARY KEY,
            computer INTEGER NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            correct INTEGER NOT NULL,
            at TEXT NOT NULL
        );
        """
    )
    columns = {row[1] for row in conn.execute("PRAGMA table_info(students)")}
    if "password_hash" not in columns:
        conn.execute("ALTER TABLE students ADD COLUMN password_hash TEXT NOT NULL DEFAULT ''")
    work_columns = {row[1] for row in conn.execute("PRAGMA table_info(work)")}
    # Last "Tekshirish" run: NULL until the student runs the code once.
    if "run_ok" not in work_columns:
        conn.execute("ALTER TABLE work ADD COLUMN run_ok INTEGER")
    if "run_output" not in work_columns:
        conn.execute("ALTER TABLE work ADD COLUMN run_output TEXT NOT NULL DEFAULT ''")
    if "run_at" not in work_columns:
        conn.execute("ALTER TABLE work ADD COLUMN run_at TEXT NOT NULL DEFAULT ''")
    conn.commit()


@contextmanager
def session():
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


def now() -> str:
    return datetime.now(UTC).isoformat()


def create_lesson(
    conn: sqlite3.Connection,
    *,
    title: str,
    topic: str,
    task: str,
    filename: str,
    starter: str,
    allow_solution: bool,
) -> int:
    cursor = conn.execute(
        """
        INSERT INTO lessons (title, topic, task, filename, starter, allow_solution, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (title, topic, task, filename, starter, int(allow_solution), now()),
    )
    conn.commit()
    return int(cursor.lastrowid)


def create_student(conn: sqlite3.Connection, name: str) -> tuple[sqlite3.Row, str]:
    clean = name.strip()
    taken = conn.execute("SELECT id FROM students WHERE name = ?", (clean,)).fetchone()
    if taken is not None:
        raise ValueError("Bu ism allaqachon bor.")
    token = secrets.token_urlsafe(24)
    password = secrets.token_hex(3)
    conn.execute(
        "INSERT INTO students (name, token, password_hash, created_at) VALUES (?, ?, ?, ?)",
        (clean, token, hash_password(password), now()),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM students WHERE token = ?", (token,)).fetchone()
    if row is None:
        raise RuntimeError("O'quvchi saqlanmadi.")
    return row, password


def reset_password(conn: sqlite3.Connection, student_id: int) -> tuple[str, str]:
    row = conn.execute("SELECT name FROM students WHERE id = ?", (student_id,)).fetchone()
    if row is None:
        raise ValueError("O'quvchi topilmadi.")
    password = secrets.token_hex(3)
    conn.execute(
        "UPDATE students SET password_hash = ? WHERE id = ?",
        (hash_password(password), student_id),
    )
    conn.commit()
    return str(row["name"]), password


def student_by_login(conn: sqlite3.Connection, name: str, password: str) -> sqlite3.Row | None:
    row = conn.execute("SELECT * FROM students WHERE name = ?", (name.strip(),)).fetchone()
    if row is None or not password_matches(password, str(row["password_hash"])):
        return None
    return row


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 120_000)
    return f"{salt.hex()}:{digest.hex()}"


def password_matches(password: str, stored: str) -> bool:
    if stored.count(":") != 1:
        return False
    salt_hex, digest_hex = stored.split(":", 1)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 120_000)
    return hmac.compare_digest(digest.hex(), digest_hex)


def assign(conn: sqlite3.Connection, student_id: int, lesson_id: int) -> None:
    lesson = conn.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    student = conn.execute("SELECT id FROM students WHERE id = ?", (student_id,)).fetchone()
    if lesson is None or student is None:
        raise ValueError("Dars yoki o'quvchi topilmadi.")
    exists = conn.execute(
        "SELECT student_id FROM work WHERE student_id = ? AND lesson_id = ?",
        (student_id, lesson_id),
    ).fetchone()
    if exists:
        return
    conn.execute(
        """
        INSERT INTO work (
            student_id, lesson_id, content, proposal, guide, help_count,
            last_error, last_question, updated_at
        ) VALUES (?, ?, ?, NULL, '', 0, '', '', ?)
        """,
        (student_id, lesson_id, lesson["starter"], now()),
    )
    conn.commit()


def student_by_token(conn: sqlite3.Connection, token: str) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM students WHERE token = ?", (token,)).fetchone()


def works_for_student(conn: sqlite3.Connection, student_id: int) -> list[sqlite3.Row]:
    return list(
        conn.execute(
            """
            SELECT work.*, lessons.title, lessons.topic, lessons.task,
                   lessons.filename, lessons.allow_solution
            FROM work
            JOIN lessons ON lessons.id = work.lesson_id
            WHERE work.student_id = ?
            ORDER BY work.updated_at DESC
            """,
            (student_id,),
        )
    )


def one_work(conn: sqlite3.Connection, student_id: int, lesson_id: int) -> sqlite3.Row | None:
    return conn.execute(
        """
        SELECT work.*, lessons.title, lessons.topic, lessons.task,
               lessons.filename, lessons.starter, lessons.allow_solution
        FROM work
        JOIN lessons ON lessons.id = work.lesson_id
        WHERE work.student_id = ? AND work.lesson_id = ?
        """,
        (student_id, lesson_id),
    ).fetchone()


def save_content(conn: sqlite3.Connection, student_id: int, lesson_id: int, content: str) -> None:
    updated = conn.execute(
        """
        UPDATE work SET content = ?, updated_at = ?
        WHERE student_id = ? AND lesson_id = ?
        """,
        (content, now(), student_id, lesson_id),
    )
    if updated.rowcount != 1:
        raise ValueError("Vazifa topilmadi.")
    conn.commit()


def save_run(conn: sqlite3.Connection, student_id: int, lesson_id: int, *, content: str, ok: bool, output: str) -> None:
    """Store the code and the result of the run made in the student's browser."""
    stamp = now()
    updated = conn.execute(
        """
        UPDATE work SET content = ?, run_ok = ?, run_output = ?, run_at = ?, updated_at = ?
        WHERE student_id = ? AND lesson_id = ?
        """,
        (content, 1 if ok else 0, output, stamp, stamp, student_id, lesson_id),
    )
    if updated.rowcount != 1:
        raise ValueError("Vazifa topilmadi.")
    conn.commit()


def save_help(
    conn: sqlite3.Connection,
    student_id: int,
    lesson_id: int,
    *,
    content: str,
    guide: str,
    proposal: str | None,
    error: str,
    question: str,
) -> int:
    row = one_work(conn, student_id, lesson_id)
    if row is None:
        raise ValueError("Vazifa topilmadi.")
    count = int(row["help_count"]) + 1
    conn.execute(
        """
        UPDATE work
        SET content = ?, guide = ?, proposal = ?, help_count = ?,
            last_error = ?, last_question = ?, updated_at = ?
        WHERE student_id = ? AND lesson_id = ?
        """,
        (content, guide, proposal, count, error, question, now(), student_id, lesson_id),
    )
    conn.commit()
    return count


def apply_proposal(conn: sqlite3.Connection, student_id: int, lesson_id: int) -> str:
    row = one_work(conn, student_id, lesson_id)
    if row is None:
        raise ValueError("Vazifa topilmadi.")
    proposal = row["proposal"]
    if not proposal:
        raise ValueError("Qo'llash uchun tayyor parcha yo'q.")
    conn.execute(
        """
        UPDATE work SET content = ?, proposal = NULL, updated_at = ?
        WHERE student_id = ? AND lesson_id = ?
        """,
        (proposal, now(), student_id, lesson_id),
    )
    conn.commit()
    return str(proposal)


def class_rows(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return list(
        conn.execute(
            """
            SELECT students.name, lessons.title, lessons.topic, work.help_count,
                   work.last_error, work.last_question, work.updated_at,
                   work.student_id, work.lesson_id, work.content, lessons.starter,
                   work.run_ok, work.run_output
            FROM work
            JOIN students ON students.id = work.student_id
            JOIN lessons ON lessons.id = work.lesson_id
            ORDER BY work.updated_at DESC
            """
        )
    )


def stuck(help_count: int, last_error: str) -> bool:
    return help_count >= 3 or bool(last_error.strip())


def save_control_event(
    conn: sqlite3.Connection,
    *,
    node_id: int,
    at: str,
    kind: str,
    ip: str,
    student_name: str,
    detail: str,
) -> None:
    conn.execute(
        """
        INSERT OR IGNORE INTO events (node_id, at, kind, ip, student_name, detail)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (node_id, at, kind[:24], ip[:64], student_name[:40], detail[:80]),
    )
    conn.commit()


def save_quiz_answer(conn: sqlite3.Connection, computer: int, question: str, answer: str, correct: bool) -> None:
    conn.execute(
        "INSERT INTO quiz_answers (computer, question, answer, correct, at) VALUES (?, ?, ?, ?, ?)",
        (int(computer), question[:200], answer[:200], 1 if correct else 0, now()),
    )
    conn.commit()
