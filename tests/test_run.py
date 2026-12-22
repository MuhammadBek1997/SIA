import json
import os
import sqlite3
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from sia.store import assign, connect, create_lesson, create_student, one_work, save_run
from sia.web import App, _teacher_page


def _lesson(conn: sqlite3.Connection) -> tuple[int, int, str]:
    lesson_id = create_lesson(
        conn,
        title="Ro'yxat",
        topic="list",
        task="TODO",
        filename="main.py",
        starter="x = 1\n",
        allow_solution=False,
    )
    student, _password = create_student(conn, "Ali")
    assign(conn, int(student["id"]), lesson_id)
    return int(student["id"]), lesson_id, str(student["token"])


class SaveRunTest(unittest.TestCase):
    def test_run_result_is_stored_with_code(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            conn = connect(Path(folder) / "class.db")
            student_id, lesson_id, _token = _lesson(conn)
            self.assertIsNone(one_work(conn, student_id, lesson_id)["run_ok"])
            save_run(conn, student_id, lesson_id, content="print(y)\n", ok=False, output="NameError: y")
            row = one_work(conn, student_id, lesson_id)
            conn.close()
        self.assertEqual(row["content"], "print(y)\n")
        self.assertEqual(row["run_ok"], 0)
        self.assertEqual(row["run_output"], "NameError: y")
        self.assertTrue(row["run_at"])

    def test_old_database_gets_new_columns(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "old.db"
            old = sqlite3.connect(path)
            old.execute(
                "CREATE TABLE work (student_id INTEGER, lesson_id INTEGER, content TEXT NOT NULL, "
                "proposal TEXT, guide TEXT NOT NULL DEFAULT '', help_count INTEGER NOT NULL DEFAULT 0, "
                "last_error TEXT NOT NULL DEFAULT '', last_question TEXT NOT NULL DEFAULT '', "
                "updated_at TEXT NOT NULL, PRIMARY KEY (student_id, lesson_id))"
            )
            old.execute("INSERT INTO work (student_id, lesson_id, content, updated_at) VALUES (1, 1, 'eski', 'x')")
            old.commit()
            old.close()
            conn = connect(path)
            row = conn.execute("SELECT content, run_ok, run_output FROM work").fetchone()
            conn.close()
        self.assertEqual(tuple(row), ("eski", None, ""))


class TeacherColumnTest(unittest.TestCase):
    def test_run_state_is_shown(self) -> None:
        base = {"name": "Ali", "topic": "list", "help_count": 0, "last_error": "", "student_id": 1, "lesson_id": 1}
        rows = [
            {**base, "run_ok": None, "run_output": ""},
            {**base, "run_ok": 1, "run_output": "salom"},
            {**base, "run_ok": 0, "run_output": "Traceback\nNameError: name 'y' is not defined"},
        ]
        with mock.patch.dict(os.environ, {"SIA_PUBLIC_URL": ""}):
            page = _teacher_page("", "", "", "", "", [], [], rows)
        self.assertIn("<th>Tekshiruv</th>", page)
        self.assertIn("<td>—</td>", page)
        self.assertIn("<td>ishladi</td>", page)
        self.assertIn("xato: NameError: name &#x27;y&#x27; is not defined", page)


class WorkerCodeTest(unittest.TestCase):
    def test_worker_source_keeps_escaped_newlines(self) -> None:
        # Inside the JS template string a bare "\n" becomes a real line break and breaks the worker.
        page = (Path(__file__).resolve().parents[1] / "web" / "student.html").read_text(encoding="utf-8")
        start = page.index("const WORKER_CODE = `")
        worker = page[start : page.index("`;", start)]
        self.assertNotIn('"\\n"', worker)  # one backslash: broken
        self.assertIn('"\\\\n"', worker)  # two backslashes: what the worker needs


class RunHttpTest(unittest.TestCase):
    def test_save_and_run_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "class.db"
            conn = connect(db)
            student_id, lesson_id, token = _lesson(conn)
            conn.close()
            with mock.patch.dict(os.environ, {"SIA_DB": str(db)}):
                server = ThreadingHTTPServer(("127.0.0.1", 0), App)
                threading.Thread(target=server.serve_forever, daemon=True).start()
                base = f"http://127.0.0.1:{server.server_address[1]}/api/s/{token}"
                try:
                    self._post(base + "/save", {"lesson_id": lesson_id, "code": "x = 2\n"})
                    state = json.loads(urllib.request.urlopen(base).read())
                    self.assertEqual(state["content"], "x = 2\n")
                    self.assertIsNone(state["run_ok"])
                    self._post(base + "/run", {"lesson_id": lesson_id, "code": "print(3)\n", "ok": True, "output": "3"})
                    state = json.loads(urllib.request.urlopen(base).read())
                finally:
                    server.shutdown()
                    server.server_close()
        self.assertEqual(state["content"], "print(3)\n")
        self.assertEqual((state["run_ok"], state["run_output"]), (1, "3"))

    def _post(self, url: str, payload: dict) -> dict:
        request = urllib.request.Request(
            url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST"
        )
        return json.loads(urllib.request.urlopen(request).read())


if __name__ == "__main__":
    unittest.main()
