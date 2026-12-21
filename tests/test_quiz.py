import json
import os
import random
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from sia.html_quiz import QUESTIONS, check_answer, new_round, quiz_page
from sia.store import connect
from sia.web import App


class ShuffleTest(unittest.TestCase):
    def test_correct_position_changes(self) -> None:
        rng = random.Random(1)
        positions = {new_round(1, rng)[2] for _ in range(40)}
        self.assertEqual(positions, {0, 1, 2})

    def test_shown_options_keep_all_variants(self) -> None:
        _ticket, shown, position = new_round(2, random.Random(5))
        self.assertEqual(sorted(shown), sorted(QUESTIONS[1][1]))
        self.assertEqual(shown[position], QUESTIONS[1][1][QUESTIONS[1][2]])

    def test_check_answer(self) -> None:
        ticket, shown, position = new_round(3)
        self.assertEqual(check_answer(3, ticket, position), (True, shown[position]))
        ticket, shown, position = new_round(3)
        wrong = (position + 1) % len(shown)
        self.assertEqual(check_answer(3, ticket, wrong), (False, shown[wrong]))

    def test_ticket_is_single_use_and_bound_to_computer(self) -> None:
        ticket, _shown, position = new_round(4)
        with self.assertRaises(ValueError):
            check_answer(5, ticket, position)
        check_answer(4, ticket, position)
        with self.assertRaises(ValueError):
            check_answer(4, ticket, position)

    def test_page_has_no_answer_marker(self) -> None:
        page = quiz_page(1, random.Random(2))
        self.assertNotIn("correct", page.split("<script>")[0])
        self.assertIn("data-pick='0'", page)


class QuizHttpTest(unittest.TestCase):
    def test_answer_is_checked_and_saved(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "class.db"
            os.environ["SIA_DB"] = str(db)
            server = ThreadingHTTPServer(("127.0.0.1", 0), App)
            port = server.server_address[1]
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                base = f"http://127.0.0.1:{port}"
                page = urllib.request.urlopen(base + "/q/1").read().decode("utf-8")
                ticket = page.split('ticket: "', 1)[1].split('"', 1)[0]
                buttons = [chunk.split("</button>", 1)[0] for chunk in page.split("data-pick='")[1:]]
                pick = next(i for i, b in enumerate(buttons) if "&lt;title&gt;" in b)
                answer = self._post(base, 1, {"ticket": ticket, "pick": pick})
                self.assertEqual(answer, {"correct": True})
                with self.assertRaises(urllib.error.HTTPError):
                    self._post(base, 1, {"ticket": ticket, "pick": pick})
            finally:
                server.shutdown()
                server.server_close()
            conn = connect(db)
            rows = list(conn.execute("SELECT computer, answer, correct FROM quiz_answers"))
            conn.close()
        self.assertEqual([tuple(row) for row in rows], [(1, "<title>", 1)])

    def _post(self, base: str, number: int, payload: dict) -> dict:
        request = urllib.request.Request(
            f"{base}/q/{number}/answer",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        return json.loads(urllib.request.urlopen(request).read())


if __name__ == "__main__":
    unittest.main()
