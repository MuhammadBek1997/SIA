import asyncio
import logging
import os
import queue
import threading
from pathlib import Path

log = logging.getLogger("sia.account")
ROOT = Path(__file__).resolve().parents[1]
SESSION = ROOT / "data" / "sia"

inbox: queue.Queue = queue.Queue()
outbox: queue.Queue = queue.Queue()
ready = False


def session_exists() -> bool:
    return SESSION.with_suffix(".session").exists()


def is_ready() -> bool:
    return ready


def enqueue_reply(user_id: int, text: str) -> None:
    outbox.put((int(user_id), text))


def drain_inbox() -> list[dict]:
    items = []
    while True:
        try:
            items.append(inbox.get_nowait())
        except queue.Empty:
            return items


def start_watcher() -> str:
    api_id = os.environ.get("TELEGRAM_API_ID", "").strip()
    api_hash = os.environ.get("TELEGRAM_API_HASH", "").strip()
    if not api_id or not api_hash:
        return "Hisob kuzatuvi kutmoqda: .env ga TELEGRAM_API_ID va TELEGRAM_API_HASH."
    if not session_exists():
        return "Hisobga hali kirilmagan. Bir marta login kerak."
    threading.Thread(target=_run, name="sia-account", daemon=True).start()
    return "Hisob kuzatuvi yoqildi. Kelgan xabar ochilmaydi."


def _run() -> None:
    try:
        asyncio.run(_watch())
    except Exception as exc:
        log.exception("Hisob kuzatuvi to'xtadi")
        inbox.put({"kind": "status", "text": f"Hisob kuzatuvi to'xtadi: {type(exc).__name__}"})


async def _watch() -> None:
    global ready
    from telethon import TelegramClient, events
    from telethon.tl.functions.messages import MarkDialogUnreadRequest
    from telethon.tl.types import InputDialogPeer

    client = TelegramClient(
        str(SESSION),
        int(os.environ["TELEGRAM_API_ID"]),
        os.environ["TELEGRAM_API_HASH"],
    )
    await client.connect()
    if not await client.is_user_authorized():
        inbox.put({"kind": "status", "text": "Sessiya yaroqsiz. Qayta login kerak."})
        await client.disconnect()
        return

    me = await client.get_me()
    seen: set[int] = set()

    @client.on(events.NewMessage(incoming=True))
    async def on_message(event):
        if not event.is_private or event.out:
            return
        if event.sender_id in {None, me.id}:
            return
        message_id = int(event.id)
        if message_id in seen:
            return
        seen.add(message_id)
        sender = await event.get_sender()
        if getattr(sender, "bot", False):
            return
        first = getattr(sender, "first_name", "") or ""
        last = getattr(sender, "last_name", "") or ""
        name = " ".join(part for part in (first, last) if part).strip()
        username = getattr(sender, "username", "") or ""
        inbox.put(
            {
                "kind": "dm",
                "user_id": int(event.sender_id),
                "name": name or username or str(event.sender_id),
                "username": username,
                "text": event.raw_text or "[matnsiz xabar]",
            }
        )

    async def pump():
        while True:
            try:
                user_id, text = outbox.get_nowait()
            except queue.Empty:
                await asyncio.sleep(0.3)
                continue
            await client.send_message(user_id, text)
            try:
                peer = await client.get_input_entity(user_id)
                await client(MarkDialogUnreadRequest(peer=InputDialogPeer(peer), unread=True))
            except Exception:
                log.warning("Suhbatni o'qilmagan qilib bo'lmadi (id=%s)", user_id, exc_info=True)

    unread = []
    async for dialog in client.iter_dialogs(limit=40):
        entity = dialog.entity
        message = dialog.message
        if not dialog.is_user or getattr(entity, "bot", False) or getattr(entity, "is_self", False):
            continue
        if not dialog.unread_count or message is None or message.out:
            continue
        first = getattr(entity, "first_name", "") or ""
        last_name = getattr(entity, "last_name", "") or ""
        name = " ".join(part for part in (first, last_name) if part).strip() or str(entity.id)
        unread.append(
            {
                "user_id": int(entity.id),
                "name": name,
                "username": getattr(entity, "username", "") or "",
                "text": message.raw_text or "[matnsiz xabar]",
            }
        )
        if len(unread) >= 8:
            break
    ready = True
    inbox.put({"kind": "unread", "items": unread})
    await asyncio.gather(client.run_until_disconnected(), pump())
