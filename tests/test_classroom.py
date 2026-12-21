import sqlite3
import tempfile
import unittest
from pathlib import Path

from sia.classroom import present, system_for
from sia.journal import read_rows, record
from sia.store import connect, hash_password, password_matches


class ClassroomRulesTest(unittest.TestCase):
    def test_password_round_trip(self) -> None:
        stored = hash_password("dars12")
        self.assertTrue(password_matches("dars12", stored))
        self.assertFalse(password_matches("boshqa", stored))

    def test_steps_change_the_help(self) -> None:
        first = system_for("funksiya", 1, False)
        second = system_for("funksiya", 2, False)
        third = system_for("funksiya", 9, False)
        allowed = system_for("funksiya", 1, True)
        self.assertIn("bitta savol", first)
        self.assertIn("bitta qadam", second)
        self.assertIn("kichik parcha", third)
        self.assertIn("Yechimni", allowed)

    def test_journal_skips_names(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "journal.jsonl"
            record(
                topic="list",
                question="append nima qiladi?",
                answer="Oxiriga qo'shadi.",
                error="TypeError",
                path=path,
            )
            rows = read_rows(path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["topic"], "list")
        self.assertNotIn("name", rows[0])

    def test_first_step_does_not_keep_a_patch(self) -> None:
        guide, proposal = present("O'ylab ko'r.\n```python\nprint(1)\n```", 1, False)
        self.assertIsNone(proposal)
        self.assertNotIn("print", guide)

    def test_old_database_gains_events_table(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "classroom.db"
            raw = sqlite3.connect(path)
            raw.execute("CREATE TABLE lessons (id INTEGER PRIMARY KEY, title TEXT)")
            raw.execute("INSERT INTO lessons (title) VALUES ('HTML')")
            raw.commit()
            raw.close()
            conn = connect(path)
            title = conn.execute("SELECT title FROM lessons").fetchone()
            columns = {row[1] for row in conn.execute("PRAGMA table_info(events)")}
            conn.close()
        self.assertEqual(title["title"], "HTML")
        self.assertIn("node_id", columns)

    def test_second_step_keeps_the_patch(self) -> None:
        guide, proposal = present("Shu qadam.\n```python\nprint(1)\n```", 2, False)
        self.assertEqual(proposal, "print(1)")
        self.assertIn("qadam", guide)


if __name__ == "__main__":
    unittest.main()
