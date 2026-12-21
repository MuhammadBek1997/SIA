import json
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from sia.nazorat import (
    OFFLINE,
    NazoratClient,
    NazoratError,
    apply_control,
    camera_decision,
    camera_prompts,
    class_report,
    collect_events,
    ensure_unlocked,
    event_line,
    owner_control,
    summarize,
    watch_unlock,
)
from sia.store import connect

SAMPLE = {
    "config": {"camWatch": True},
    "rows": [
        {"ip": "192.168.0.1", "name": "Ali", "online": True, "locked": False},
        {"ip": "192.168.0.2", "name": "", "online": True, "locked": True},
        {"ip": "192.168.0.3", "name": "  ", "online": False, "locked": False},
    ],
}


class _Quiz(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        pin = self.headers.get("x-pin")
        self.server.pins.append(pin)  # type: ignore[attr-defined]
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            body = b'{"ok": true}'
        elif parsed.path == "/api/admin/data":
            body = json.dumps(SAMPLE).encode("utf-8")
        elif parsed.path == "/api/admin/events":
            after = int(parse_qs(parsed.query).get("after", ["0"])[0] or "0")
            rows = getattr(self.server, "events", [])
            fresh = [row for row in rows if int(row.get("id") or 0) > after]
            body = json.dumps({"events": fresh}).encode("utf-8")
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        self.server.pins.append(self.headers.get("x-pin"))  # type: ignore[attr-defined]
        try:
            payload = json.loads(raw.decode("utf-8"))
        except ValueError:
            payload = {}
        if not isinstance(payload, dict):
            payload = {}
        self.server.posts.append((self.path, payload))  # type: ignore[attr-defined]
        if self.path == "/api/admin/lock":
            body = json.dumps({"ok": True, "locked": True, "minutes": payload.get("minutes", 1)}).encode("utf-8")
        elif self.path in {"/api/admin/unlock", "/api/admin/unlock-all", "/api/admin/deny"}:
            body = b'{"ok": true}'
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:
        return


class SummaryTest(unittest.TestCase):
    def test_counts_online_locked_and_unnamed(self) -> None:
        text = summarize(SAMPLE)
        self.assertEqual(
            text,
            "2/3 ulangan. Bloklangan: 1. Ism kiritmagan: 2. Kamera kuzatuvi: yoqilgan.",
        )

    def test_camera_off_when_flag_missing(self) -> None:
        text = summarize({"rows": [], "config": {}})
        self.assertIn("Kamera kuzatuvi: o'chirilgan.", text)
        self.assertIn("0/0 ulangan.", text)


class ClientTest(unittest.TestCase):
    def setUp(self) -> None:
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Quiz)
        self.server.pins = []  # type: ignore[attr-defined]
        self.server.posts = []  # type: ignore[attr-defined]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_report_matches_server(self) -> None:
        client = NazoratClient(f"http://127.0.0.1:{self.port}", pin="sinov", timeout=2)
        health = client.health()
        self.assertEqual(health.get("ok"), True)
        self.assertEqual(class_report(client), summarize(SAMPLE))

    def test_pin_header_is_sent(self) -> None:
        client = NazoratClient(f"http://127.0.0.1:{self.port}", pin="sinov", timeout=2)
        client.data()
        self.assertIn("sinov", self.server.pins)  # type: ignore[attr-defined]

    def test_empty_pin_sends_no_header(self) -> None:
        client = NazoratClient(f"http://127.0.0.1:{self.port}", pin="", timeout=2)
        client.health()
        self.assertIn(None, self.server.pins)  # type: ignore[attr-defined]


class OfflineTest(unittest.TestCase):
    def test_missing_server_returns_text(self) -> None:
        client = NazoratClient("http://127.0.0.1:1", pin="", timeout=1)
        self.assertEqual(class_report(client), OFFLINE)

    def test_lock_offline_raises(self) -> None:
        client = NazoratClient("http://127.0.0.1:1", pin="", timeout=1)
        with self.assertRaises(NazoratError):
            client.lock("192.168.0.1", 1)


class ControlParseTest(unittest.TestCase):
    def test_lock_by_seat_and_minutes(self) -> None:
        parsed = owner_control("/blok 5 2")
        self.assertEqual(parsed, {"action": "lock", "target": "5", "minutes": 2.0})

    def test_long_name_and_cap(self) -> None:
        parsed = owner_control("/blok Ali Vali 30")
        self.assertEqual(parsed["target"], "Ali Vali")  # type: ignore[index]
        self.assertEqual(parsed["minutes"], 10)  # type: ignore[index]

    def test_unlock_all(self) -> None:
        self.assertEqual(owner_control("/och hammasi"), {"action": "unlock-all"})

    def test_other_command_ignored(self) -> None:
        self.assertIsNone(owner_control("/sinf"))


class LockTest(unittest.TestCase):
    def setUp(self) -> None:
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Quiz)
        self.server.pins = []  # type: ignore[attr-defined]
        self.server.posts = []  # type: ignore[attr-defined]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]
        self.client = NazoratClient(f"http://127.0.0.1:{self.port}", pin="sinov", timeout=2)
        self.hosts = ["192.168.0.1", "192.168.0.2"]

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_lock_by_name(self) -> None:
        text, watch = apply_control(self.client, {"action": "lock", "target": "Ali", "minutes": 1}, self.hosts)
        self.assertEqual(text, "Ali (1-o'rin) 1 daqiqaga bloklandi.")
        self.assertEqual(watch, {"ip": "192.168.0.1", "minutes": 1.0})
        self.assertEqual(self.server.posts[0][0], "/api/admin/lock")  # type: ignore[attr-defined]
        self.assertEqual(self.server.posts[0][1]["ip"], "192.168.0.1")  # type: ignore[attr-defined]
        self.assertIn("sinov", self.server.pins)  # type: ignore[attr-defined]

    def test_unlock_one_and_all(self) -> None:
        one, watch = apply_control(self.client, {"action": "unlock", "target": "2"}, self.hosts)
        self.assertEqual(one, "2-o'rin ochildi.")
        self.assertIsNone(watch)
        all_text, _ = apply_control(self.client, {"action": "unlock-all"}, self.hosts)
        self.assertEqual(all_text, "Hamma qulf ochildi.")
        paths = [item[0] for item in self.server.posts]  # type: ignore[attr-defined]
        self.assertEqual(paths, ["/api/admin/unlock", "/api/admin/unlock-all"])

    def test_missing_student(self) -> None:
        text, watch = apply_control(self.client, {"action": "lock", "target": "Yo'q", "minutes": 1}, self.hosts)
        self.assertEqual(text, "Topilmadi.")
        self.assertIsNone(watch)
        self.assertEqual(self.server.posts, [])  # type: ignore[attr-defined]

    def test_still_locked_is_opened(self) -> None:
        note = ensure_unlocked(self.client, "192.168.0.2", self.hosts)
        self.assertEqual(note, "2-o'rin qulfda qolgan edi. Ochib qo'ydim.")
        self.assertEqual(self.server.posts[0][0], "/api/admin/unlock")  # type: ignore[attr-defined]

    def test_open_computer_stays_quiet(self) -> None:
        self.assertIsNone(ensure_unlocked(self.client, "192.168.0.1", self.hosts))
        self.assertEqual(self.server.posts, [])  # type: ignore[attr-defined]

    def test_deny_posts_ip(self) -> None:
        body = self.client.deny("192.168.0.2")
        self.assertEqual(body.get("ok"), True)
        self.assertEqual(self.server.posts[-1], ("/api/admin/deny", {"ip": "192.168.0.2"}))  # type: ignore[attr-defined]

    def test_watch_reports_a_stuck_lock(self) -> None:
        heard: list[str] = []
        watch_unlock(self.client, "192.168.0.2", 1, heard.append, self.hosts, delay=0.05)
        for _ in range(30):
            if heard:
                break
            time.sleep(0.05)
        self.assertEqual(heard, ["2-o'rin qulfda qolgan edi. Ochib qo'ydim."])


class CameraPromptTest(unittest.TestCase):
    def test_prompt_uses_seat_and_does_not_repeat(self) -> None:
        payload = {
            "requests": [
                {
                    "ip": "192.168.0.1",
                    "name": "Ali",
                    "req": {"t": 1_000_000, "reason": "turdi", "sec": 8},
                }
            ]
        }
        seen: set[tuple[str, int]] = set()
        hosts = ["192.168.0.1"]
        first = camera_prompts(payload, hosts, 1_010_000, seen)
        second = camera_prompts(payload, hosts, 1_010_000, seen)
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])
        self.assertEqual(
            first[0]["text"], "Ali (1-o'rin): kamerada bosh ko'rinmay qoldi (8 soniya). 1 daqiqa bloklaymizmi?"
        )
        self.assertNotIn("192.168", first[0]["text"])
        buttons = first[0]["keyboard"][0]
        self.assertEqual(buttons[0]["text"], "Ha, 1 daqiqa")
        self.assertEqual(buttons[1]["callback_data"], "cam:no:192.168.0.1:1000000")

    def test_old_and_sideways_requests_are_skipped(self) -> None:
        now = 200_000
        payload = {
            "requests": [
                {"ip": "192.168.0.1", "name": "Ali", "req": {"t": now - 91_000, "reason": "turdi", "sec": 8}},
                {"ip": "192.168.0.2", "name": "Vali", "req": {"t": now, "reason": "alangladi", "sec": 8}},
            ]
        }
        seen: set[tuple[str, int]] = set()
        self.assertEqual(camera_prompts(payload, ["192.168.0.1", "192.168.0.2"], now, seen), [])

    def test_only_owner_can_accept(self) -> None:
        yes = camera_decision("cam:yes:192.168.0.1:1000000", True)
        no = camera_decision("cam:no:192.168.0.1:1000000", True)
        other = camera_decision("cam:yes:192.168.0.1:1000000", False)
        self.assertEqual(yes["lock"], True)
        self.assertEqual(yes["minutes"], 1.0)
        self.assertEqual(no["text"], "Bloklanmadi.")
        self.assertEqual(no["lock"], False)
        self.assertEqual(other["text"], "Bu tugma faqat o'qituvchi uchun.")
        self.assertEqual(other["lock"], False)
        self.assertEqual(no["ip"], "192.168.0.1")


class EventLineTest(unittest.TestCase):
    def test_terminal_lines_skip_camera_questions(self) -> None:
        hosts = ["192.168.0.1"]
        row = {"ip": "192.168.0.1", "name": "Ali", "kind": "sayt", "detail": "sayt:youtube.com"}
        self.assertEqual(event_line(row, hosts), "Ali (1-o'rin): YouTube ochildi, 1 daqiqa bloklandi.")
        self.assertIsNone(event_line({"ip": "192.168.0.1", "name": "Ali", "kind": "sorov"}, hosts))
        self.assertEqual(
            event_line({"ip": "192.168.0.1", "name": "Ali", "kind": "uzilish"}, hosts),
            "Ali (1-o'rin): aloqa uzildi.",
        )


class CollectEventTest(unittest.TestCase):
    def setUp(self) -> None:
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Quiz)
        self.server.pins = []  # type: ignore[attr-defined]
        self.server.posts = []  # type: ignore[attr-defined]
        self.server.events = [  # type: ignore[attr-defined]
            {
                "id": 1,
                "t": 1_700_000_000_000,
                "kind": "sayt",
                "ip": "192.168.0.1",
                "name": "Ali",
                "detail": "sayt:youtube.com",
            },
        ]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]
        self.client = NazoratClient(f"http://127.0.0.1:{self.port}", pin="", timeout=2)
        self.folder = tempfile.TemporaryDirectory()
        self.db = connect(Path(self.folder.name) / "classroom.db")
        self.offset = Path(self.folder.name) / "nazorat_offset.txt"

    def tearDown(self) -> None:
        self.db.close()
        self.folder.cleanup()
        self.server.shutdown()
        self.server.server_close()

    def test_first_catch_up_is_quiet_and_restart_does_not_repeat(self) -> None:
        hosts = ["192.168.0.1"]
        first = collect_events(self.client, hosts, self.db, self.offset)
        self.assertEqual(first, [])
        stored = self.db.execute("SELECT kind, student_name FROM events WHERE node_id = 1").fetchone()
        self.assertEqual(stored["kind"], "sayt")
        self.assertEqual(stored["student_name"], "Ali")
        self.server.events.append(  # type: ignore[attr-defined]
            {
                "id": 2,
                "t": 1_700_000_003_000,
                "kind": "sayt",
                "ip": "192.168.0.1",
                "name": "Ali",
                "detail": "sayt:youtube.com",
            }
        )
        second = collect_events(self.client, hosts, self.db, self.offset)
        self.assertEqual(second, ["Ali (1-o'rin): YouTube ochildi, 1 daqiqa bloklandi."])
        self.assertNotIn("192.168", second[0])
        again = collect_events(self.client, hosts, self.db, self.offset)
        self.assertEqual(again, [])
        count = self.db.execute("SELECT COUNT(*) AS n FROM events").fetchone()
        self.assertEqual(count["n"], 2)
