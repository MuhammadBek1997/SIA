import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from sia import lesson_desk
from sia.nazorat import DEFAULT_HOSTS, NazoratClient, NazoratError, load_hosts

PIN = "sinov-pin"
DATA = {
    "config": {"askNames": True},
    "rows": [
        {"ip": "10.0.0.1", "name": "Ali", "online": True, "seat": 1, "conduct": {"site": 2}},
        {"ip": "10.0.0.2", "name": "", "online": True},
    ],
}


class _Node(BaseHTTPRequestHandler):
    """Node that refuses any request without the right PIN, like Node with NAZORAT_PIN set."""

    def _reply(self, payload: dict) -> None:
        if self.headers.get("x-pin") != PIN:
            self.send_response(401)
            self.end_headers()
            return
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/api/admin/data":
            self._reply(DATA)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self) -> None:
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.server.posts.append(self.path)  # type: ignore[attr-defined]
        if self.path == "/api/admin/start-class":
            self._reply({"ok": True})
        elif self.path == "/api/admin/seats-moved":
            self._reply({"ok": True, "known": 5})
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, fmt: str, *args) -> None:
        return


class DeskWithPinTest(unittest.TestCase):
    def setUp(self) -> None:
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Node)
        self.server.posts = []  # type: ignore[attr-defined]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_terminal_works_when_node_needs_pin(self) -> None:
        with mock.patch.dict(os.environ, {"NAZORAT_URL": self.url, "NAZORAT_PIN": PIN}):
            client = NazoratClient(timeout=2)
        self.assertEqual(lesson_desk._status(client), "Ulangan: 2. Ism yozgan: 1. Ism so'rash: ochiq.")
        self.assertIn("Ali (1-o'rin)", lesson_desk._conduct(client))
        client.start_class()
        self.assertEqual(client.seats_moved().get("known"), 5)
        self.assertEqual(
            self.server.posts,  # type: ignore[attr-defined]
            ["/api/admin/start-class", "/api/admin/seats-moved"],
        )

    def test_wrong_pin_is_reported_as_offline(self) -> None:
        client = NazoratClient(self.url, pin="xato", timeout=2)
        with self.assertRaises(NazoratError):
            lesson_desk._status(client)


class HostsPathTest(unittest.TestCase):
    def test_default_hosts_live_in_project_data(self) -> None:
        self.assertEqual(DEFAULT_HOSTS, Path(lesson_desk.__file__).resolve().parents[1] / "data" / "hosts.json")

    def test_env_path_wins(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "hosts.json"
            file.write_text('["10.0.0.1", "10.0.0.2"]', encoding="utf-8")
            with mock.patch.dict(os.environ, {"NAZORAT_HOSTS": str(file)}):
                self.assertEqual(load_hosts(), ["10.0.0.1", "10.0.0.2"])


if __name__ == "__main__":
    unittest.main()
