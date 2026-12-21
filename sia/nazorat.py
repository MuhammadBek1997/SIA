import json
import os
import re
import sqlite3
import threading
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

OFFLINE = "Nazorat serveri javob bermayapti."
DEFAULT_URL = "http://127.0.0.1:3010"
TIMEOUT = 5.0
DATA = Path(__file__).resolve().parents[1] / "data"
# NAZORAT_HOSTS bo'sh bo'lsa: data\hosts.json (Node'dagi hosts.json nusxasi).
DEFAULT_HOSTS = DATA / "hosts.json"
OFFSET_FILE = DATA / "nazorat_offset.txt"
IP_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")


class NazoratError(Exception):
    pass


class NazoratClient:
    def __init__(self, url: str | None = None, pin: str | None = None, timeout: float = TIMEOUT) -> None:
        raw_url = url if url is not None else os.environ.get("NAZORAT_URL", "")
        self.url = (raw_url.strip() or DEFAULT_URL).rstrip("/")
        raw_pin = pin if pin is not None else os.environ.get("NAZORAT_PIN", "")
        self.pin = raw_pin.strip()
        self.timeout = timeout

    def health(self) -> dict[str, Any]:
        return self._get("/health")

    def data(self) -> dict[str, Any]:
        return self._get("/api/admin/data")

    def requests(self) -> dict[str, Any]:
        return self._get("/api/admin/requests")

    def events(self, after: int = 0) -> dict[str, Any]:
        return self._get(f"/api/admin/events?after={max(0, int(after))}")

    def _headers(self) -> dict[str, str]:
        if not self.pin:
            return {}
        return {"x-pin": self.pin}

    def _get(self, path: str) -> dict[str, Any]:
        try:
            response = httpx.get(self.url + path, headers=self._headers(), timeout=self.timeout)
        except httpx.HTTPError:
            raise NazoratError(OFFLINE) from None
        if response.status_code >= 400:
            raise NazoratError(OFFLINE)
        try:
            body = response.json()
        except ValueError:
            raise NazoratError(OFFLINE) from None
        if not isinstance(body, dict):
            raise NazoratError(OFFLINE)
        return body

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        headers = self._headers()
        headers["Content-Type"] = "application/json"
        try:
            response = httpx.post(self.url + path, headers=headers, json=payload, timeout=self.timeout)
        except httpx.HTTPError:
            raise NazoratError(OFFLINE) from None
        if response.status_code >= 400:
            raise NazoratError(OFFLINE)
        try:
            body = response.json()
        except ValueError:
            raise NazoratError(OFFLINE) from None
        if not isinstance(body, dict):
            raise NazoratError(OFFLINE)
        return body

    def lock(self, ip: str, minutes: float) -> dict[str, Any]:
        return self._post("/api/admin/lock", {"ip": ip, "minutes": minutes})

    def unlock(self, ip: str) -> dict[str, Any]:
        return self._post("/api/admin/unlock", {"ip": ip})

    def unlock_all(self) -> dict[str, Any]:
        return self._post("/api/admin/unlock-all", {})

    def deny(self, ip: str) -> dict[str, Any]:
        return self._post("/api/admin/deny", {"ip": ip})

    def start_class(self) -> dict[str, Any]:
        return self._post("/api/admin/start-class", {})

    def seats_moved(self) -> dict[str, Any]:
        return self._post("/api/admin/seats-moved", {})


def summarize(payload: dict[str, Any]) -> str:
    rows = payload.get("rows")
    if not isinstance(rows, list):
        rows = []
    online = 0
    locked = 0
    unnamed = 0
    for row in rows:
        if not isinstance(row, dict):
            continue
        if row.get("online") is True:
            online += 1
        if row.get("locked") is True:
            locked += 1
        if not str(row.get("name") or "").strip():
            unnamed += 1
    config = payload.get("config")
    watching = isinstance(config, dict) and config.get("camWatch") is True
    camera = "yoqilgan" if watching else "o'chirilgan"
    return f"{online}/{len(rows)} ulangan. Bloklangan: {locked}. Ism kiritmagan: {unnamed}. Kamera kuzatuvi: {camera}."


def class_report(client: NazoratClient | None = None) -> str:
    try:
        body = (client or NazoratClient()).data()
    except NazoratError as exc:
        return str(exc)
    return summarize(body)


def load_hosts(path: Path | None = None) -> list[str]:
    file = path if path is not None else Path(os.environ.get("NAZORAT_HOSTS", "") or DEFAULT_HOSTS)
    try:
        raw = json.loads(file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(raw, list):
        return []
    return [str(item) for item in raw if isinstance(item, str)]


def seat_number(ip: str, hosts: list[str]) -> int:
    try:
        index = hosts.index(ip)
    except ValueError:
        return 0
    # hosts.json skips the repaired seat 22, so later rows are seats 23 and 24.
    if index < 21:
        return index + 1
    return index + 2


def clamp_minutes(value: float) -> float:
    if value < 0.2:
        return 0.2
    if value > 10:
        return 10
    return value


def _minutes_text(value: float) -> str:
    if abs(value - round(value)) < 1e-6:
        return str(int(round(value)))
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text


def _norm(value: str) -> str:
    return " ".join(value.strip().lower().split())


def place_label(row: dict[str, Any], hosts: list[str]) -> str:
    name = str(row.get("name") or "").strip()
    seat = seat_number(str(row.get("ip") or ""), hosts)
    if name and seat:
        return f"{name} ({seat}-o'rin)"
    if name:
        return name
    if seat:
        return f"{seat}-o'rin"
    return "Kompyuter"


def resolve_row(rows: list[Any], hosts: list[str], target: str) -> dict[str, Any] | str:
    wanted = target.strip()
    if not wanted:
        return "Kimni yozish kerak?"
    if wanted.isdigit():
        seat = int(wanted)
        if seat == 22:
            return "22-o'rin ta'mirda."
        ip = ""
        for item in hosts:
            if seat_number(item, hosts) == seat:
                ip = item
                break
        if not ip:
            return "Bu o'rin ro'yxatda yo'q."
        wanted = ip
    found: list[dict[str, Any]] = []
    key = _norm(wanted)
    for row in rows:
        if not isinstance(row, dict):
            continue
        ip = str(row.get("ip") or "")
        if IP_RE.match(wanted) and ip == wanted:
            return row
        if _norm(str(row.get("name") or "")) == key and key:
            found.append(row)
    if len(found) == 1:
        return found[0]
    if len(found) > 1:
        return "Bu ism bir nechta. O'rin raqamini yozing."
    return "Topilmadi."


def owner_control(text: str) -> dict[str, Any] | None:
    parts = text.split()
    if not parts:
        return None
    command = parts[0].split("@", 1)[0].lower()
    if command == "/blok":
        if len(parts) < 2:
            return {"error": "Kimni bloklash kerak? Masalan: /blok 5 1"}
        minutes = 1.0
        target_parts = parts[1:]
        if len(target_parts) >= 2:
            try:
                minutes = float(target_parts[-1].replace(",", "."))
            except ValueError:
                pass
            else:
                target_parts = target_parts[:-1]
        if not target_parts:
            return {"error": "Kimni bloklash kerak? Masalan: /blok 5 1"}
        return {"action": "lock", "target": " ".join(target_parts), "minutes": clamp_minutes(minutes)}
    if command == "/och":
        if len(parts) < 2:
            return {"error": "Kimni ochish kerak? /och 5 yoki /och hammasi"}
        rest = " ".join(parts[1:])
        if _norm(rest) in {"hammasi", "hamma", "all"}:
            return {"action": "unlock-all"}
        return {"action": "unlock", "target": rest}
    return None


def apply_control(
    client: NazoratClient,
    parsed: dict[str, Any],
    hosts: list[str] | None = None,
) -> tuple[str, dict[str, Any] | None]:
    seat_hosts = hosts if hosts is not None else load_hosts()
    action = str(parsed.get("action") or "")
    if action == "unlock-all":
        client.unlock_all()
        return "Hamma qulf ochildi.", None
    rows = client.data().get("rows")
    if not isinstance(rows, list):
        rows = []
    row = resolve_row(rows, seat_hosts, str(parsed.get("target") or ""))
    if isinstance(row, str):
        return row, None
    ip = str(row.get("ip") or "")
    label = place_label(row, seat_hosts)
    if action == "unlock":
        client.unlock(ip)
        return f"{label} ochildi.", None
    minutes = clamp_minutes(float(parsed.get("minutes") or 1))
    result = client.lock(ip, minutes)
    if result.get("locked") is not True:
        return f"{label} bloklanmadi.", None
    actual = result.get("minutes")
    if isinstance(actual, (int, float)) and not isinstance(actual, bool):
        minutes = clamp_minutes(float(actual))
    return f"{label} {_minutes_text(minutes)} daqiqaga bloklandi.", {"ip": ip, "minutes": minutes}


def ensure_unlocked(client: NazoratClient, ip: str, hosts: list[str] | None = None) -> str | None:
    seat_hosts = hosts if hosts is not None else load_hosts()
    rows = client.data().get("rows")
    if not isinstance(rows, list):
        return None
    for row in rows:
        if not isinstance(row, dict) or str(row.get("ip") or "") != ip:
            continue
        if row.get("locked") is True:
            client.unlock(ip)
            return f"{place_label(row, seat_hosts)} qulfda qolgan edi. Ochib qo'ydim."
        return None
    return None


def watch_unlock(
    client: NazoratClient,
    ip: str,
    minutes: float,
    tell: Callable[[str], None],
    hosts: list[str] | None = None,
    delay: float | None = None,
) -> None:
    wait = minutes * 60 + 15 if delay is None else delay

    def run() -> None:
        try:
            note = ensure_unlocked(client, ip, hosts)
        except NazoratError:
            tell(OFFLINE)
            return
        if note:
            tell(note)

    timer = threading.Timer(wait, run)
    timer.daemon = True
    timer.start()


def event_line(row: dict[str, Any], hosts: list[str]) -> str | None:
    """One terminal sentence. Camera questions are asked separately, so those kinds stay quiet."""
    if not isinstance(row, dict):
        return None
    kind = str(row.get("kind") or "")
    if kind in {"sorov", "rad"}:
        return None
    label = place_label({"ip": str(row.get("ip") or ""), "name": str(row.get("name") or "")}, hosts)
    detail = str(row.get("detail") or "").strip().lower()
    if kind == "sayt" or detail.startswith("sayt:"):
        return f"{label}: YouTube ochildi, 1 daqiqa bloklandi."
    if kind == "blok":
        return f"{label}: bloklandi."
    if kind == "ochilish":
        return f"{label}: ochildi."
    if kind == "uzilish":
        return f"{label}: aloqa uzildi."
    return None


def load_event_offset(path: Path | None = None) -> int:
    file = path if path is not None else OFFSET_FILE
    try:
        return max(0, int(file.read_text(encoding="utf-8").strip() or "0"))
    except (OSError, ValueError):
        return 0


def save_event_offset(value: int, path: Path | None = None) -> None:
    file = path if path is not None else OFFSET_FILE
    file.parent.mkdir(parents=True, exist_ok=True)
    temporary = file.with_suffix(".tmp")
    temporary.write_text(str(max(0, int(value))), encoding="utf-8")
    temporary.replace(file)


def collect_events(
    client: NazoratClient,
    hosts: list[str],
    conn: sqlite3.Connection,
    offset_path: Path | None = None,
) -> list[str]:
    """Store new control events. The first catch-up stays quiet so a restart does not repeat them."""
    from sia.store import save_control_event

    file = offset_path if offset_path is not None else OFFSET_FILE
    fresh = not file.exists()
    after = load_event_offset(file)
    body = client.events(after)
    rows = body.get("events")
    if not isinstance(rows, list):
        return []
    last = after
    lines: list[str] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        try:
            node_id = int(row.get("id") or 0)
            stamp = int(row.get("t") or 0)
        except (TypeError, ValueError):
            continue
        if node_id <= last:
            continue
        when = datetime.fromtimestamp(max(stamp, 0) / 1000, UTC).isoformat()
        save_control_event(
            conn,
            node_id=node_id,
            at=when,
            kind=str(row.get("kind") or ""),
            ip=str(row.get("ip") or ""),
            student_name=str(row.get("name") or ""),
            detail=str(row.get("detail") or ""),
        )
        last = node_id
        if fresh:
            continue
        line = event_line(row, hosts)
        if line:
            lines.append(line)
    if fresh or last != after:
        save_event_offset(last, file)
    return lines


def camera_reason(raw: str) -> str | None:
    text = raw.strip().lower()
    if "alangladi" in text:
        return None
    if "proxy" in text or "qarshi" in text:
        return "qarshi kamerada o'rnida ko'rinmadi"
    return "kamerada bosh ko'rinmay qoldi"


def camera_prompts(
    payload: dict[str, Any],
    hosts: list[str],
    now_ms: int,
    seen: set[tuple[str, int]],
) -> list[dict[str, Any]]:
    items = payload.get("requests") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        return []
    prompts: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        req = item.get("req")
        if not isinstance(req, dict):
            continue
        ip = str(item.get("ip") or "")
        try:
            stamp = int(req.get("t") or 0)
        except (TypeError, ValueError):
            continue
        key = (ip, stamp)
        if key in seen or stamp <= 0:
            continue
        seen.add(key)
        if now_ms - stamp > 90000:
            continue
        reason = camera_reason(str(req.get("reason") or req.get("kind") or ""))
        if reason is None:
            continue
        try:
            sec = int(req.get("sec") or 0)
        except (TypeError, ValueError):
            sec = 0
        label = place_label({"ip": ip, "name": item.get("name") or ""}, hosts)
        token = f"{ip}:{stamp}"
        prompts.append(
            {
                "text": f"{label}: {reason} ({sec} soniya). 1 daqiqa bloklaymizmi?",
                "ip": ip,
                "t": stamp,
                "keyboard": [
                    [
                        {"text": "Ha, 1 daqiqa", "callback_data": f"cam:yes:{token}"},
                        {"text": "Yo'q", "callback_data": f"cam:no:{token}"},
                    ]
                ],
            }
        )
    return prompts


def camera_decision(data: str, is_owner: bool) -> dict[str, Any]:
    if not is_owner:
        return {"text": "Bu tugma faqat o'qituvchi uchun.", "lock": False}
    parts = data.split(":")
    if len(parts) != 4 or parts[0] != "cam" or parts[1] not in {"yes", "no"} or not IP_RE.match(parts[2]):
        return {"text": "Eski tugma.", "lock": False}
    if parts[1] == "no":
        return {"text": "Bloklanmadi.", "lock": False, "ip": parts[2]}
    return {"text": "", "lock": True, "ip": parts[2], "minutes": 1.0}
