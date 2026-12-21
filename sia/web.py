import hashlib
import hmac
import json
import logging
import os
import secrets
import threading
import time
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse

from dotenv import load_dotenv

from sia.classroom import help_student
from sia.core.log import mask_path, setup_logging
from sia.files import read_lesson_file
from sia.html_quiz import QUESTIONS, check_answer, quiz_page
from sia.store import (
    apply_proposal,
    assign,
    class_rows,
    create_lesson,
    create_student,
    one_work,
    reset_password,
    save_content,
    save_help,
    save_quiz_answer,
    save_run,
    session,
    stuck,
    student_by_login,
    student_by_token,
    works_for_student,
)

log = logging.getLogger("sia.web")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDENT_PAGE = os.path.join(ROOT, "web", "student.html")
HELP_LIMIT = 20
FLASH_LIMIT = 50
_hits: dict[str, list[float]] = {}
_flash: dict[str, dict[str, str]] = {}
_flash_lock = threading.Lock()


def teacher_password() -> str:
    value = os.environ.get("SIA_TEACHER_PASSWORD", "")
    if len(value) < 6:
        raise RuntimeError("SIA_TEACHER_PASSWORD .env da kamida 6 belgi bo'lsin.")
    return value


def teacher_cookie(headers: str) -> bool:
    token = ""
    for part in headers.split(";"):
        name, _, value = part.strip().partition("=")
        if name == "sia_teacher":
            token = value
    if token.count(".") != 1:
        return False
    value, mac = token.split(".", 1)
    expected = hmac.new(teacher_password().encode(), value.encode(), hashlib.sha256).hexdigest()
    return value == "ok" and hmac.compare_digest(mac, expected)


def signed_cookie() -> str:
    mac = hmac.new(teacher_password().encode(), b"ok", hashlib.sha256).hexdigest()
    return f"ok.{mac}"


def put_flash(data: dict[str, str]) -> str:
    key = secrets.token_urlsafe(12)
    with _flash_lock:
        while len(_flash) >= FLASH_LIMIT:
            _flash.pop(next(iter(_flash)))
        _flash[key] = data
    return key


def take_flash(key: str) -> dict[str, str]:
    with _flash_lock:
        return _flash.pop(key, None) or {}


def allow_help(token: str) -> bool:
    moment = time.monotonic()
    recent = [item for item in _hits.get(token, []) if moment - item < 600]
    if len(recent) >= 8:
        _hits[token] = recent
        return False
    recent.append(moment)
    _hits[token] = recent
    return True


class App(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlparse(self.path)
        if path.path == "/":
            self._redirect("/teacher" if self._teacher() else "/login")
            return
        if path.path == "/login":
            self._html(_login_page(""))
            return
        if path.path == "/kirish":
            self._html(_student_login_page(""))
            return
        if path.path == "/teacher":
            self._teacher_page(path.query)
            return
        if path.path.startswith("/s/"):
            self._student_page(path.path)
            return
        if path.path.startswith("/api/s/"):
            self._student_state(path)
            return
        if path.path.startswith("/q/"):
            self._quiz(path.path)
            return
        if path.path.startswith("/teacher/code/"):
            self._teacher_code(path.path)
            return
        self._text(404, "Topilmadi")

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            if path == "/login":
                self._login()
            elif path == "/kirish":
                self._student_login()
            elif path == "/logout":
                self._logout()
            elif path == "/lessons":
                self._create_lesson()
            elif path == "/students":
                self._create_student()
            elif path == "/students/reset":
                self._reset_student()
            elif path == "/assign":
                self._assign()
            elif path.startswith("/api/s/") and path.endswith("/help"):
                self._help(path)
            elif path.startswith("/api/s/") and path.endswith("/apply"):
                self._apply(path)
            elif path.startswith("/api/s/") and path.endswith("/save"):
                self._save(path)
            elif path.startswith("/api/s/") and path.endswith("/run"):
                self._run(path)
            elif path.startswith("/q/") and path.endswith("/answer"):
                self._quiz_answer(path)
            else:
                self._text(404, "Topilmadi")
        except ValueError as error:
            self._fail(str(error))
        except RuntimeError as error:
            self._fail(str(error))

    def log_message(self, fmt: str, *args: object) -> None:
        # The default log would print student tokens from /s/<token> links.
        return

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        method = self.command or "-"
        log.info("%s %s %s %s", self.client_address[0], method, mask_path(self.path or ""), code)

    def _teacher(self) -> bool:
        return teacher_cookie(self.headers.get("Cookie", ""))

    def _need_teacher(self) -> bool:
        if self._teacher():
            return True
        self._redirect("/login")
        return False

    def _login(self) -> None:
        form = self._form()
        given = form.get("password", "")
        if not _same_secret(given, teacher_password()):
            self._html(_login_page("Parol noto'g'ri."), 401)
            return
        self.send_response(303)
        self.send_header("Set-Cookie", "sia_teacher=" + signed_cookie() + "; HttpOnly; SameSite=Lax; Path=/")
        self.send_header("Location", "/teacher")
        self.end_headers()

    def _logout(self) -> None:
        self.send_response(303)
        self.send_header("Set-Cookie", "sia_teacher=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0")
        self.send_header("Location", "/login")
        self.end_headers()

    def _create_lesson(self) -> None:
        if not self._need_teacher():
            return
        form = self._form()
        filename, starter = read_lesson_file(form.get("file", ""))
        title = _clean(form.get("title", ""), "Dars nomi kerak.")
        topic = _clean(form.get("topic", ""), "Mavzu kerak.")
        task = _clean(form.get("task", ""), "Vazifa matni kerak.")
        with session() as conn:
            create_lesson(
                conn,
                title=title,
                topic=topic,
                task=task,
                filename=filename,
                starter=starter,
                allow_solution=form.get("allow", "") == "1",
            )
        self._redirect("/teacher?ok=lesson")

    def _create_student(self) -> None:
        if not self._need_teacher():
            return
        name = _clean(self._form().get("name", ""), "Ism kerak.")
        with session() as conn:
            student, password = create_student(conn, name)
        key = put_flash({"name": name, "code": password, "token": str(student["token"])})
        self._redirect("/teacher?ok=student&f=" + quote(key))

    def _reset_student(self) -> None:
        if not self._need_teacher():
            return
        try:
            student_id = int(self._form().get("student_id", "0"))
        except ValueError as error:
            raise ValueError("O'quvchini tanlang.") from error
        with session() as conn:
            name, password = reset_password(conn, student_id)
        key = put_flash({"name": name, "code": password})
        self._redirect("/teacher?ok=student&f=" + quote(key))

    def _student_login(self) -> None:
        if not allow_help("login:" + self.client_address[0]):
            self._html(_student_login_page("Juda ko'p urinish. Biroz kuting."), 429)
            return
        form = self._form()
        with session() as conn:
            student = student_by_login(conn, form.get("name", ""), form.get("password", ""))
        if student is None:
            self._html(_student_login_page("Ism yoki parol noto'g'ri."), 401)
            return
        self._redirect("/s/" + str(student["token"]))

    def _assign(self) -> None:
        if not self._need_teacher():
            return
        form = self._form()
        with session() as conn:
            assign(conn, int(form.get("student_id", "0")), int(form.get("lesson_id", "0")))
        self._redirect("/teacher?ok=assign")

    def _student_page(self, path: str) -> None:
        token = path.split("/")[2] if path.count("/") >= 2 else ""
        with session() as conn:
            if student_by_token(conn, token) is None:
                self._text(404, "Havola yaroqsiz.")
                return
        self._html(open(STUDENT_PAGE, encoding="utf-8").read())

    def _student_state(self, parsed: object) -> None:
        parts = [bit for bit in str(parsed.path).split("/") if bit]
        if len(parts) < 3:
            self._json(404, {"error": "Havola yaroqsiz."})
            return
        token = parts[2]
        lesson_raw = parse_qs(parsed.query).get("dars", [""])[0]
        with session() as conn:
            student = student_by_token(conn, token)
            if student is None:
                self._json(404, {"error": "Havola yaroqsiz."})
                return
            chosen = _choose_work(conn, int(student["id"]), lesson_raw)
            if chosen is None:
                self._json(404, {"error": "Senga hali dars biriktirilmagan."})
                return
            self._json(200, _public_work(chosen))

    def _save(self, path: str) -> None:
        token = path.split("/")[3]
        body = self._json_body()
        with session() as conn:
            student = _must_student(conn, token)
            save_content(conn, int(student["id"]), int(body.get("lesson_id", 0)), str(body.get("code", ""))[:60_000])
        self._json(200, {"ok": True})

    def _run(self, path: str) -> None:
        token = path.split("/")[3]
        body = self._json_body()
        with session() as conn:
            student = _must_student(conn, token)
            save_run(
                conn,
                int(student["id"]),
                int(body.get("lesson_id", 0)),
                content=str(body.get("code", ""))[:60_000],
                ok=body.get("ok") is True,
                output=str(body.get("output", ""))[:4000],
            )
        self._json(200, {"ok": True})

    def _help(self, path: str) -> None:
        token = path.split("/")[3]
        if not allow_help(token):
            self._json(429, {"error": "Yordam juda tez ketdi. Biroz kuting."})
            return
        body = self._json_body()
        with session() as conn:
            student = _must_student(conn, token)
            row = one_work(conn, int(student["id"]), int(body.get("lesson_id", 0)))
            if row is None:
                raise ValueError("Vazifa topilmadi.")
            if int(row["help_count"]) >= HELP_LIMIT:
                raise ValueError("Bu dars uchun yordam chegarasi tugadi.")
            guide, proposal = help_student(
                topic=str(row["topic"]),
                question=str(body.get("question", "")),
                error=str(body.get("error", "")),
                code=str(body.get("code", "")),
                context=str(row["task"]),
                step=int(body.get("step", 1) or 1),
                allow_solution=bool(row["allow_solution"]),
            )
            if proposal and len(proposal) > 20_000:
                proposal = None
            count = save_help(
                conn,
                int(student["id"]),
                int(row["lesson_id"]),
                content=str(body.get("code", ""))[:60_000],
                guide=guide,
                proposal=proposal,
                error=str(body.get("error", ""))[:2000],
                question=str(body.get("question", ""))[:2000],
            )
        self._json(200, {"guide": guide, "proposal": bool(proposal), "help_count": count})

    def _apply(self, path: str) -> None:
        token = path.split("/")[3]
        body = self._json_body()
        with session() as conn:
            student = _must_student(conn, token)
            content = apply_proposal(conn, int(student["id"]), int(body.get("lesson_id", 0)))
        self._json(200, {"content": content})

    def _quiz(self, path: str) -> None:
        parts = [bit for bit in path.split("/") if bit]
        if len(parts) != 2 or not parts[1].isdigit():
            self._text(404, "Savol topilmadi")
            return
        try:
            self._html(quiz_page(int(parts[1])))
        except ValueError:
            self._text(404, "Savol topilmadi")

    def _quiz_answer(self, path: str) -> None:
        parts = [bit for bit in path.split("/") if bit]
        if len(parts) != 3 or not parts[1].isdigit() or not 1 <= int(parts[1]) <= len(QUESTIONS):
            self._json(404, {"error": "Savol topilmadi"})
            return
        number = int(parts[1])
        body = self._json_body()
        pick = body.get("pick")
        if isinstance(pick, bool) or not isinstance(pick, int):
            raise ValueError("Variant tanlanmadi.")
        ticket = str(body.get("ticket") or "")
        correct, answer = check_answer(number, ticket, pick)
        question = QUESTIONS[number - 1][0]
        with session() as conn:
            save_quiz_answer(conn, number, question, answer, correct)
        self._json(200, {"correct": correct})

    def _teacher_page(self, query: str) -> None:
        if not self._need_teacher():
            return
        args = parse_qs(query)
        with session() as conn:
            lessons = list(conn.execute("SELECT * FROM lessons ORDER BY id DESC"))
            students = list(conn.execute("SELECT * FROM students ORDER BY id DESC"))
            rows = class_rows(conn)
        host = self.headers.get("Host", "127.0.0.1:8765")
        flash = take_flash(args.get("f", [""])[0])
        token = flash.get("token", "")
        link = f"http://{host}/s/{token}" if token else ""
        notice = args.get("msg", [""])[0] if args.get("ok", [""])[0] == "err" else ""
        self._html(
            _teacher_page(
                args.get("ok", [""])[0],
                notice,
                link,
                flash.get("name", ""),
                flash.get("code", ""),
                lessons,
                students,
                rows,
            )
        )

    def _teacher_code(self, path: str) -> None:
        if not self._need_teacher():
            return
        bits = [bit for bit in path.split("/") if bit]
        if len(bits) != 4:
            self._text(404, "Topilmadi")
            return
        with session() as conn:
            row = one_work(conn, int(bits[2]), int(bits[3]))
        if row is None:
            self._text(404, "Topilmadi")
            return
        self._html(
            "<!DOCTYPE html><meta charset='utf-8'><title>Kod</title>"
            f"<p><a href='/teacher'>Orqaga</a></p><pre>{escape(str(row['content']))}</pre>"
        )

    def _form(self) -> dict[str, str]:
        raw = self._read()
        parsed = parse_qs(raw.decode("utf-8", errors="replace"), keep_blank_values=True)
        return {key: values[0] for key, values in parsed.items()}

    def _json_body(self) -> dict[str, object]:
        data = json.loads(self._read().decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("So'rov noto'g'ri.")
        return data

    def _read(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0"))
        if length > 80_000:
            raise ValueError("So'rov juda katta.")
        return self.rfile.read(length)

    def _fail(self, message: str) -> None:
        log.warning("%s %s: %s", self.command, mask_path(self.path or ""), message)
        if self.path.startswith(("/api/", "/q/")):
            self._json(400, {"error": message})
            return
        self._redirect("/teacher?ok=err&msg=" + quote(message[:180]))

    def _redirect(self, location: str) -> None:
        self.send_response(303)
        self.send_header("Location", location)
        self.end_headers()

    def _html(self, page: str, status: int = 200) -> None:
        body = page.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict[str, object]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _text(self, status: int, message: str) -> None:
        body = message.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def _same_secret(given: str, expected: str) -> bool:
    given_bytes = given.encode()
    expected_bytes = expected.encode()
    if len(given_bytes) != len(expected_bytes):
        hmac.compare_digest(expected_bytes, expected_bytes)
        return False
    return hmac.compare_digest(given_bytes, expected_bytes)


def _clean(value: str, empty: str) -> str:
    text = " ".join(value.split()).strip()
    if len(text) < 2:
        raise ValueError(empty)
    return text[:500]


def _choose_work(conn: object, student_id: int, lesson_raw: str) -> object:
    rows = works_for_student(conn, student_id)
    if not rows:
        return None
    if not lesson_raw:
        return rows[0]
    for row in rows:
        if str(row["lesson_id"]) == lesson_raw:
            return row
    return None


def _must_student(conn: object, token: str) -> object:
    student = student_by_token(conn, token)
    if student is None:
        raise ValueError("Havola yaroqsiz.")
    return student


def _public_work(row: object) -> dict[str, object]:
    return {
        "lesson_id": row["lesson_id"],
        "title": row["title"],
        "filename": row["filename"],
        "content": row["content"],
        "guide": row["guide"],
        "proposal": bool(row["proposal"]),
        "run_ok": row["run_ok"],
        "run_output": row["run_output"],
    }


def _student_login_page(message: str) -> str:
    note = f"<p>{escape(message)}</p>" if message else ""
    return (
        "<!DOCTYPE html><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>SIA</title>"
        "<form method='post' action='/kirish' style='max-width:360px;margin:48px auto;font:18px/1.4 sans-serif'>"
        "<h1>SIA dars</h1>"
        f"{note}<label>Ism<br><input name='name' required></label>"
        "<label>Parol<br><input name='password' type='password' required></label>"
        "<p><button>Kirish</button></p></form>"
    )


def _login_page(message: str) -> str:
    note = f"<p>{escape(message)}</p>" if message else ""
    return (
        "<!DOCTYPE html><meta charset='utf-8'><title>SIA</title>"
        "<form method='post' action='/login' style='max-width:320px;margin:48px auto;font-family:sans-serif'>"
        "<h1>SIA o'qituvchi</h1>"
        f"{note}<label>Parol<br><input name='password' type='password' required></label>"
        "<p><button>Kirish</button></p></form>"
    )


def _teacher_page(
    ok: str,
    notice: str,
    link: str,
    student_name: str,
    student_code: str,
    lessons: list,
    students: list,
    rows: list,
) -> str:
    notes = {"lesson": "Dars ochildi.", "assign": "Dars biriktirildi."}
    note = escape(notice or notes.get(ok, ""))
    code_html = ""
    if student_name and student_code:
        code_html = (
            f"<p><strong>{escape(student_name)}</strong> paroli: "
            f"<strong>{escape(student_code)}</strong>. "
            "Bola /kirish sahifasida shu ism va parolni yozadi.</p>"
        )
    link_html = f"<p>To'g'ridan-to'g'ri havola: <a href='{escape(link)}'>{escape(link)}</a></p>" if link else ""
    public = _public_base()
    door = (
        f"<p>Bolalar kirish sahifasi: <a href='{escape(public)}/kirish'>{escape(public)}/kirish</a></p>"
        if public
        else ""
    )
    lesson_options = "".join(f"<option value='{row['id']}'>{escape(str(row['title']))}</option>" for row in lessons)
    student_options = "".join(f"<option value='{row['id']}'>{escape(str(row['name']))}</option>" for row in students)
    body = []
    for row in rows:
        mark = "qiynalyapti" if stuck(int(row["help_count"]), str(row["last_error"])) else "ishlayapti"
        code_link = f"/teacher/code/{row['student_id']}/{row['lesson_id']}"
        if row["run_ok"] is None:
            run = "—"
        elif row["run_ok"]:
            run = "ishladi"
        else:
            last = str(row["run_output"]).strip().splitlines()[-1:] or [""]
            run = f"xato: {escape(last[0][:80])}"
        body.append(
            "<tr>"
            f"<td>{escape(str(row['name']))}</td>"
            f"<td>{escape(str(row['topic']))}</td>"
            f"<td>{mark}</td>"
            f"<td>{run}</td>"
            f"<td>{int(row['help_count'])}</td>"
            f"<td>{escape(str(row['last_error']))}</td>"
            f"<td><a href='{code_link}'>kod</a></td>"
            "</tr>"
        )
    table = "".join(body) or "<tr><td colspan='7'>Hali urinish yo'q.</td></tr>"
    return f"""<!DOCTYPE html>
<meta charset="utf-8">
<title>SIA o'qituvchi</title>
<style>
  body {{ margin: 24px; font: 16px/1.45 "Segoe UI", sans-serif; color: #1c1917; }}
  form, table {{ margin: 16px 0 28px; }}
  input, textarea {{ width: min(520px, 100%); display: block; margin: 6px 0 12px; padding: 8px; }}
  table {{ border-collapse: collapse; width: 100%; }}
  td, th {{ border-bottom: 1px solid #e7e5e4; text-align: left; padding: 8px; vertical-align: top; }}
</style>
<p><form method="post" action="/logout"><button>Chiqish</button></form></p>
<p>{note}</p>
{door}
{code_html}
{link_html}
<h1>Dars</h1>
<form method="post" action="/lessons">
  <label>Nomi<input name="title" required></label>
  <label>Mavzu<input name="topic" required></label>
  <label>Vazifa<textarea name="task" required></textarea></label>
  <label>Loyihadagi fayl, masalan oddiytilda/README.md<input name="file" required></label>
  <label><input name="allow" value="1" type="checkbox"> To'liq yechimga ruxsat</label>
  <button>Darsni ochish</button>
</form>
<h2>O'quvchi</h2>
<form method="post" action="/students">
  <label>Ism<input name="name" required></label>
  <button>Hisob ochish</button>
</form>
<form method="post" action="/students/reset">
  <select name="student_id">{student_options}</select>
  <button>Yangi parol</button>
</form>
<h2>Biriktirish</h2>
<form method="post" action="/assign">
  <select name="student_id">{student_options}</select>
  <select name="lesson_id">{lesson_options}</select>
  <button>Biriktirish</button>
</form>
<h2>Sinf</h2>
<table>
  <tr><th>O'quvchi</th><th>Mavzu</th><th>Holat</th><th>Tekshiruv</th><th>Yordam</th><th>Oxirgi xato</th><th></th></tr>
  {table}
</table>
"""


def _public_base() -> str:
    raw = os.environ.get("SIA_PUBLIC_URL", "").strip()
    if raw:
        return raw.rstrip("/")
    path = os.path.join(ROOT, "data", "public_url.txt")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            return handle.read().strip().rstrip("/")
    return ""


class LoggingServer(ThreadingHTTPServer):
    def handle_error(self, request: object, client_address: tuple[str, int]) -> None:
        log.exception("So'rovni bajarishda kutilmagan xato (%s)", client_address[0])


def main() -> None:
    load_dotenv()
    setup_logging("web")
    teacher_password()
    port = int(os.environ.get("SIA_PORT", "8765"))
    server = LoggingServer(("0.0.0.0", port), App)
    log.info("SIA sinf: http://127.0.0.1:%s/teacher", port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info("Veb server to'xtatildi.")


if __name__ == "__main__":
    main()
