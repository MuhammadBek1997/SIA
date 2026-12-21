# S.I.A.

Sinf yordamchisi: dars sayti (o'quvchilarga 3 bosqichli yordam), o'qituvchi uchun dars terminali, sinf nazorati (Node orqali kompyuterlarni bloklash) va Telegram bot.

Rejalar: [docs/SIA-umumiy-tz.md](docs/SIA-umumiy-tz.md) (nima), [docs/SIA-ish-rejasi.md](docs/SIA-ish-rejasi.md) (qachon), [docs/SIA-kodlash-rejasi.md](docs/SIA-kodlash-rejasi.md) (qanday).

## O'rnatish

Python 3.11 yoki undan yangisi kerak. Windows'da ham, Linux'da ham ishlaydi.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.lock
copy .env.example .env
```

Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
cp .env.example .env
```

Keyin `.env` ni to'ldiring (pastdagi jadval). `.env` ni gitga qo'ymang: unda kalitlar va parollar turadi.

Quyidagi buyruqlar Windows uchun yozilgan. Linux'da `.venv\Scripts\python` o'rniga `.venv/bin/python` yozing.

## Jarayonlar

Har jarayon alohida terminalda ishga tushiriladi. Hammasi bitta `data\classroom.db` bazasidan foydalanadi.

| Jarayon | Buyruq | Nima qiladi | Kerakli sozlamalar |
|---|---|---|---|
| Dars sayti | `.venv\Scripts\python -m sia.web` | O'qituvchi sahifasi `http://127.0.0.1:8765/teacher`, o'quvchilar `/kirish`, quiz `/q/<komp raqami>` | `SIA_TEACHER_PASSWORD`; yordam uchun model sozlamalari |
| Dars terminali | `.venv\Scripts\python -m sia.lesson_desk` | O'qituvchi kompyuterida, faqat dars paytida: darsni boshlash, holat, hulq, kamera so'rovlariga "ha"/"yo'q" | `NAZORAT_URL`, `NAZORAT_PIN`, `NAZORAT_HOSTS` |
| Telegram bot | `.venv\Scripts\python -m sia.telegram_bot` | Ega buyruqlari (`/sinf`, `/blok`, `/och`, `/yoz`, `/xabar` ...), mijozlar xabarlari, hisob kuzatuvi | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_OWNER_ID`, `GEMINI_API_KEY`; nazorat uchun `NAZORAT_*` |
| Hisobga kirish (bir marta) | `.venv\Scripts\python -m sia.account_login` | Telegram hisobiga kirib, `data\sia.session` ni saqlaydi. Shundan keyin bot hisobdagi xabarlarni kuzatadi | `TELEGRAM_API_ID`, `TELEGRAM_API_HASH` |
| Terminal suhbati | `.venv\Scripts\python -m sia.main` | Gemini bilan terminalda yozishish | `GEMINI_API_KEY` |

Node (sinf nazorati serveri) alohida repozitoriyda turadi va alohida ishga tushiriladi. Dars terminali, bot va `/sinf` buyrug'i unga `NAZORAT_URL` orqali murojaat qiladi. Node'da PIN yoqilgan bo'lsa, `NAZORAT_PIN` ham xuddi shunday bo'lishi kerak.

## `.env` sozlamalari

Namuna: [.env.example](.env.example). Bo'sh qoldirilgan sozlama standart qiymatni oladi.

| Sozlama | Majburiy | Standart | Izoh |
|---|---|---|---|
| `GEMINI_API_KEY` | bot va yordam uchun | — | Google AI Studio kaliti |
| `GEMINI_TEXT_MODEL` | yo'q | `gemini-3.5-flash-lite` | Gemini modeli |
| `SIA_BRAIN` | yo'q | `gemini` | Dars saytidagi yordam modeli: `gemini` yoki `openai` (OpenAI formatidagi istalgan server, masalan Ollama) |
| `SIA_BRAIN_BASE_URL`, `SIA_BRAIN_API_KEY`, `SIA_BRAIN_MODEL` | `SIA_BRAIN=openai` bo'lsa | — | OpenAI formatidagi server manzili, kaliti va modeli |
| `TELEGRAM_BOT_TOKEN` | bot uchun | — | @BotFather bergan token |
| `TELEGRAM_OWNER_ID` | bot uchun | — | Egasining Telegram ID si. Busiz bot hech kimni ega deb tanimaydi (botga yozsangiz, ID ingizni aytadi) |
| `TELEGRAM_API_ID`, `TELEGRAM_API_HASH` | hisob kuzatuvi uchun | — | my.telegram.org dan olinadi |
| `SIA_TEACHER_PASSWORD` | dars sayti uchun | — | O'qituvchi paroli, kamida 6 belgi |
| `SIA_PORT` | yo'q | `8765` | Dars sayti porti |
| `SIA_PUBLIC_URL` | yo'q | `data\public_url.txt` dagi manzil | O'quvchilarga ko'rsatiladigan tashqi manzil |
| `SIA_PROJECTS_ROOT` | yo'q | loyiha papkasining ota papkasi | Dars fayllari olinadigan papka |
| `SIA_DB` | yo'q | `data\classroom.db` | SQLite baza |
| `SIA_JOURNAL` | yo'q | `data\lesson_journal.jsonl` | Yordam so'rovlari jurnali (ismsiz) |
| `NAZORAT_URL` | yo'q | `http://127.0.0.1:3010` | Node manzili |
| `NAZORAT_PIN` | Node'da PIN bo'lsa | — | Node PIN'i |
| `NAZORAT_HOSTS` | yo'q | `data\hosts.json` | Kompyuterlar IP ro'yxati (Node'dagi `hosts.json`). Topilmasa o'rin raqamlari chiqmaydi |
| `SIA_LOG_DIR` | yo'q | `data\logs` | Jurnallar papkasi |
| `SIA_LOG_LEVEL` | yo'q | `INFO` | `DEBUG`, `INFO` yoki `WARNING` |

## Jurnallar

Har jarayon o'z faylini yozadi: `data\logs\sia-web.log`, `sia-bot.log`, `sia-desk.log`. Har kecha yangi fayl ochiladi va 30 kunlik fayl saqlanadi. Darsdan keyin nima bo'lganini shu fayllardan ko'rish mumkin. Jurnalga parollar, PIN, o'quvchi tokenlari va xabar matnlari yozilmaydi.

## Ishlab chiquvchi uchun

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m ruff check sia tests
.venv\Scripts\python -m ruff format sia tests
.venv\Scripts\python -m pytest
```

Har PR'da GitHub Actions xuddi shu tekshiruvlarni Windows'da va Linux'da bajaradi. Bog'liqlik qo'shilsa yoki yangilansa: avval `requirements.txt` ga yoziladi, keyin toza venv'da o'rnatib `pip freeze` bilan `requirements.lock` yangilanadi. Bu ish alohida PR'da qilinadi.

PR qoidalari: [docs/SIA-kodlash-rejasi.md](docs/SIA-kodlash-rejasi.md) 4-bo'lim.
