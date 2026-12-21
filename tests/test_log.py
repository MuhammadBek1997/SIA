import logging
import tempfile
import unittest
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

from sia.core.log import mask_path, setup_logging


class SetupLoggingTest(unittest.TestCase):
    def test_writes_daily_rotated_file(self) -> None:
        root = logging.getLogger("sia")
        before = list(root.handlers)
        with tempfile.TemporaryDirectory() as folder:
            try:
                target = setup_logging("sinov", console=False, folder=Path(folder))
                logging.getLogger("sia.sinov").warning("Node javob bermadi")
                added = [h for h in root.handlers if h not in before]
                for handler in added:
                    handler.flush()
                self.assertEqual(target.name, "sia-sinov.log")
                self.assertIn("Node javob bermadi", target.read_text(encoding="utf-8"))
                rotating = [h for h in added if isinstance(h, TimedRotatingFileHandler)]
                self.assertEqual(len(rotating), 1)
                self.assertEqual(rotating[0].when, "MIDNIGHT")
                # A second call does not double the handlers.
                setup_logging("sinov", console=False, folder=Path(folder))
                self.assertEqual(len([h for h in root.handlers if h not in before]), 1)
            finally:
                for handler in [h for h in root.handlers if h not in before]:
                    root.removeHandler(handler)
                    handler.close()


class MaskPathTest(unittest.TestCase):
    def test_student_token_is_hidden(self) -> None:
        self.assertEqual(mask_path("/s/abc123"), "/s/***")
        self.assertEqual(mask_path("/api/s/abc123/help"), "/api/s/***/help")
        self.assertEqual(mask_path("/api/s/abc123?x=1"), "/api/s/***")

    def test_other_paths_stay(self) -> None:
        self.assertEqual(mask_path("/teacher"), "/teacher")
        self.assertEqual(mask_path("/q/3/answer"), "/q/3/answer")


if __name__ == "__main__":
    unittest.main()
