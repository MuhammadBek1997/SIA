import asyncio
import os

from dotenv import load_dotenv
from telethon import TelegramClient

from sia.account import SESSION


async def main() -> None:
    load_dotenv()
    api_id = os.environ.get("TELEGRAM_API_ID", "").strip()
    api_hash = os.environ.get("TELEGRAM_API_HASH", "").strip()
    if not api_id or not api_hash:
        raise SystemExit("Avval .env ga TELEGRAM_API_ID va TELEGRAM_API_HASH yozing.")
    phone = input("Telefon raqam (+998...): ").strip()
    client = TelegramClient(str(SESSION), int(api_id), api_hash)
    await client.start(phone=phone)
    me = await client.get_me()
    print(f"Kirildi: {me.first_name}. Sessiya saqlandi.")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
