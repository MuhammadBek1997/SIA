import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from sia.files import read_lesson_file
from sia.store import apply_proposal, assign, connect, create_lesson, create_student, one_work
from sia.web import App
from http.server import ThreadingHTTPServer


class FileGuardTest(unittest.TestCase):
    def test_blocks_secrets_and_escape(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / ".env").write_text("API_KEY=secret", encoding="utf-8")
            (root / "ok.py").write_text("print('salom')\n", encoding="utf-8")
            nested = root / "node_modules"
            nested.mkdir()
            (nested / "a.py").write_text("x = 1\n", encoding="utf-8")
            name, text = read_lesson_file("ok.py", root)
            self.assertEqual(name, "ok.py")
            self.assertIn("salom", text)
            with self.assertRaises(ValueError):
                read_lesson_file(".env", root)
            with self.assertRaises(ValueError):
                read_lesson_file("../ok.py", root)
            with self.assertRaises(ValueError):
                read_lesson_file("node_modules/a.py", root)


class ApplyTest(unittest.TestCase):
    def test_apply_writes_the_stored_patch_only(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            conn = connect(Path(folder) / "class.db")
            lesson_id = create_lesson(
                conn,
                title="List",
                topic="list",
                task="append ni tushuntir",
                filename="work.py",
                starter="items = []\n",
                allow_solution=False,
            )
            student, _password = create_student(conn, "Ali")
            assign(conn, int(student["id"]), lesson_id)
            with self.assertRaises(ValueError):
                apply_proposal(conn, int(student["id"]), lesson_id)
            conn.execute(
                "UPDATE work SET proposal = ? WHERE student_id = ? AND lesson_id = ?",
                ("items.append(1)\n", student["id"], lesson_id),
            )
            conn.commit()
            written = apply_proposal(conn, int(student["id"]), lesson_id)
            row = one_work(conn, int(student["id"]), lesson_id)
            conn.close()
        self.assertEqual(written, "items.append(1)\n")
        self.assertEqual(row["content"], "items.append(1)\n")
        self.assertIsNone(row["proposal"])


class WebFlowTest(unittest.TestCase):
    def test_student_can_apply_without_a_model_call(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "lesson.py").write_text("x = 1\n", encoding="utf-8")
            os.environ["SIA_DB"] = str(root / "class.db")
            os.environ["SIA_JOURNAL"] = str(root / "journal.jsonl")
            os.environ["SIA_PROJECTS_ROOT"] = str(root)
            os.environ["SIA_TEACHER_PASSWORD"] = "sinov-parol"
            server = ThreadingHTTPServer(("127.0.0.1", 0), App)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                self._flow(port)
            finally:
                server.shutdown()
                server.server_close()

    def _flow(self, port: int) -> None:
        base = f"http://127.0.0.1:{port}"
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        denied = urllib.request.Request(base + "/login", data=b"password=xato", method="POST")
        with self.assertRaises(urllib.error.HTTPError):
            opener.open(denied)
        opener.open(urllib.request.Request(base + "/login", data=b"password=sinov-parol", method="POST"))
        opener.open(
            urllib.request.Request(
                base + "/lessons",
                data="title=List&topic=list&task=append&file=lesson.py".encode(),
                method="POST",
            )
        )
        from urllib.parse import parse_qs, urlparse

        student_page = opener.open(
            urllib.request.Request(base + "/students", data=b"name=Ali", method="POST")
        )
        landed = student_page.geturl()
        query = parse_qs(urlparse(landed).query)
        self.assertNotIn("code", query)
        self.assertNotIn("token", query)
        html = student_page.read().decode("utf-8")
        self.assertIn("paroli:", html)
        token = html.split("/s/", 1)[1].split("'", 1)[0]
        again = opener.open(landed).read().decode("utf-8")
        self.assertNotIn("paroli:", again)
        opener.open(
            urllib.request.Request(
                base + "/assign",
                data=b"student_id=1&lesson_id=1",
                method="POST",
            )
        )
        state = json.loads(urllib.request.urlopen(base + "/api/s/" + token).read())
        self.assertEqual(state["content"], "x = 1\n")
        import sia.classroom as classroom

        def fake_ask(system: str, history: list[dict[str, str]]) -> str:
            return "Keyingi qadam shu.\n```python\nitems = []\nitems.append(1)\n```"

        original = classroom.ask
        classroom.ask = fake_ask
        try:
            body = json.dumps(
                {
                    "lesson_id": state["lesson_id"],
                    "question": "append qayerga yoziladi?",
                    "error": "",
                    "code": state["content"],
                    "step": 2,
                }
            ).encode()
            help_response = json.loads(
                urllib.request.urlopen(
                    urllib.request.Request(
                        base + "/api/s/" + token + "/help",
                        data=body,
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                ).read()
            )
        finally:
            classroom.ask = original
        self.assertTrue(help_response["proposal"])
        self.assertNotIn("Ali", Path(os.environ["SIA_JOURNAL"]).read_text(encoding="utf-8"))
        applied = json.loads(
            urllib.request.urlopen(
                urllib.request.Request(
                    base + "/api/s/" + token + "/apply",
                    data=json.dumps({"lesson_id": state["lesson_id"]}).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
            ).read()
        )
        self.assertIn("append", applied["content"])


if __name__ == "__main__":
    unittest.main()
