# S.I.A — kodlash rejasi

Sana: 19.12.2026. Asos: `docs\SIA-umumiy-tz.md` (nima qurish kerak) va `docs\SIA-ish-rejasi.md` (qachon). Bu hujjat **qanday qurishni** belgilaydi: kodni qoralamadan ishonchli tizimga qanday olib o'tish, qaysi tartibda va qaysi qoidalar bilan.

## 0. Asosiy tamoyil

**Hammasini birdan qayta yozish yo'q.** Dars sayti va nazorat haqiqiy darslarda ishlatilmoqda. Kod qism-qism almashtiriladi: yangi qatlam yoziladi, eski kod bittalab unga o'tkaziladi, har qadamdan keyin testlar o'tadi va tizim ishlashda davom etadi.

Kodga katta o'zgarish faqat shu o'zgarishni talab qiladigan funksiya kerak bo'lganda kiritiladi. Masalan, Telegram bot rollar qo'shilishidan oldin qayta tuziladi. Ungacha unga tegilmaydi.

---

## 1. Hozirgi kod: baho (19.12.2026)

### 1.1 Yaxshi tomonlari (saqlanadi)
- Kichik funksiyalar, o'zbekcha xato matnlari, type hint'lar.
- SQL so'rovlari parametrli. Parollar PBKDF2 bilan saqlanadi, HTML escape qilinadi.
- `files.py` fayl himoyasi va `classroom.py` dagi 3 bosqichli yordam mantig'i aniq va test qilingan.
- `nazorat.py` toza yozilgan: tarmoqqa bog'liq qism (client) va mantiq (`resolve_row`, `camera_prompts`, `event_line`) bir-biridan ajratilgan, testlari bor.
- 32 ta test o'tadi.

### 1.2 Xatolar (darhol tuzatiladi)
| # | Xato | Qayerda | Oqibat |
|---|---|---|---|
| X1 ✅ | `reply_targets` va `reply_names` hech qayerda to'ldirilmaydi | `telegram_bot.py` | Ega A odamning xabariga reply qilib `/yoz` yozsa, javob **oxirgi yozgan odamga** ketadi. Bu boshqa odam bo'lishi mumkin |
| X2 ✅ | Quizda to'g'ri javob doim 1-variant, aralashtirilmaydi, javob yozilmaydi | `html_quiz.py` | Bola birinchi tugmani bosib ham to'g'ri javob beradi |
| X3 ✅ | Dars terminali Node'ga PIN'siz va manzili qattiq yozilgan holda murojaat qiladi (`urllib`, `nazorat.py` ishlatilmaydi) | `lesson_desk.py` | S.I.A boshqa kompyuterga ko'chsa, terminal ishlamay qoladi |
| X4 | O'rin raqami `hosts.json` dagi indeksdan hisoblanadi (`index < 21` degan qo'lda yozilgan shart) | `nazorat.py` `seat_number` | Ro'yxat o'zgarsa, o'rinlar jimgina siljib ketadi |
| X5 ✅ | `DEFAULT_HOSTS = C:\Users\Muhammad\...` | `nazorat.py` | Boshqa kompyuterda ishlamaydi |
| X6 | JSON fayllar bir nechta oqimdan atomik bo'lmagan usulda yoziladi | `contacts.py`, `standing.py`, `character.py`, `memory.py` | Bir vaqtda yozilganda fayl buzilishi mumkin |

✅ — tuzatilgan (K0, `main` da). X4 K2-5 da, X6 K2-3 da yopiladi.

### 1.3 Tuzilmadagi kamchiliklar
| # | Muammo | Nima uchun muhim |
|---|---|---|
| T1 | `telegram_bot.py` dagi `main()` taxminan 370 qator, hamma buyruq bitta `while` ichida | Har yangi buyruq va rol uni yanada kattalashtiradi, sinab bo'lmaydi |
| T2 | Ma'lumot 10 dan ortiq joyda: JSON fayllar, txt fayllar va SQLite | Zaxira olish, ko'chirish va PostgreSQL'ga o'tish qiyin |
| T3 | Sozlamalar har modulda `os.environ` dan alohida o'qiladi, standart qiymatlar ham har xil joyda | Qaysi sozlama nima ekanini bilish uchun butun kodni o'qish kerak |
| T4 | Jurnal yuritish (logging) yo'q, faqat `print`. Veb server jurnali ataylab o'chirilgan | Darsda biror narsa buzilsa, nima bo'lganini bilib bo'lmaydi |
| T5 | Veb sahifalar `f-string` ichida, server `http.server` asosida | Shaxsiy loginlar, rollar va HTTPS uchun yetarli emas |
| T6 | `chat.py` va `brain.py` deyarli bir xil kod | Bitta joyda tuzatilgan xato ikkinchisida qolib ketadi |
| T7 | Bot `account.py` bilan oqim va navbat (queue) orqali ishlaydi. Bot sinxron, Telethon esa asinxron | Murakkab va xatoga moyil. Ikkalasini bitta asyncio tsiklida ishlatish mumkin |
| T8 | Bog'liqliklar versiyasiz (`requirements.txt`), CI yo'q, linter yo'q | Boshqa kompyuterda boshqa versiya o'rnatilib, tizim buzilishi mumkin |
| T9 | Bazadagi migratsiyalar `_migrate()` ichida qo'lda yozilgan, versiya hisobi yo'q | Jadvallar ko'paygan sari xavfli bo'ladi |
| T10 | `tools.py`, `agents.py` bo'sh, `main.py` faqat Gemini bilan ishlaydi | Kod yordamchisi yo'nalishi hali boshlanmagan |

---

## 2. Maqsadli arxitektura

### 2.1 Texnologiya tanlovi

| Qism | Hozir | Keyin | Qachon | Nega |
|---|---|---|---|---|
| Sozlamalar | `os.environ` hamma joyda | `sia/core/config.py`: bitta `Settings` (pydantic-settings) | K2 | Sozlama bir joyda yoziladi, ishga tushishda tekshiriladi |
| Jurnal | `print` | `logging`: faylga va konsolga, kunlik rotatsiya | K0 | Darsdan keyin nima bo'lganini ko'rish mumkin bo'ladi |
| Baza | SQLite va JSON fayllar | SQLAlchemy 2 (Core), Alembic migratsiyalari, avval SQLite | K2 | PostgreSQL'ga o'tish (M5) kodni qayta yozmasdan bajariladi |
| Veb | `http.server` va `f-string` | FastAPI, Jinja2 shablonlari, uvicorn. Oldida Caddy (HTTPS) | K3 | Sessiyalar, rollar, HTTPS, avtomatik API hujjati |
| Telegram | Qo'lda yozilgan `getUpdates` tsikli | aiogram 3 (router va middleware). Telethon shu asyncio tsiklida ishlaydi | K4 | Buyruqlar alohida fayllarga bo'linadi. Rollar middleware orqali tekshiriladi. Oqim va navbat kerak bo'lmaydi |
| Model | `chat.py` va `brain.py` | `sia/brain/`: provayder interfeysi (Gemini, OpenAI formati, Ollama) va zaxira modelga o'tish | K2 | Bitta joyda yoziladi, kalit tugasa Ollama'ga o'tadi |
| Node bilan aloqa | `nazorat.py` (httpx) va `lesson_desk.py` (urllib) | Faqat `sia/control/client.py`, shartnoma testi bilan | K2 | Node'ga bitta yo'l bilan murojaat qilinadi |
| Video | — | Alohida xizmat (jarayon), S.I.A ga HTTP orqali hodisa yuboradi | K6 | GPU ishi asosiy dasturni sekinlashtirmaydi. Alohida yangilanadi |
| Testlar | unittest | pytest (eski unittest testlari o'zgarmasdan ishlayveradi) | K0 | Qulay fixture'lar va parametrlash |
| Sifat | — | ruff (lint va format), mypy (faqat `core` va domen modullarida), GitHub Actions | K0 | Har PR avtomatik tekshiriladi |

Bu tanlovlar tavsiya. Har biri o'z bosqichi boshlanganda yana bir bor ko'rib chiqiladi. Hammasi uchun asosiy talab bitta: Windows'da ham, Linux'da ham ishlashi kerak.

### 2.2 Papka tuzilmasi (oxirgi holat)

```
sia/
  core/            config.py, db.py, log.py, errors.py, clock.py
  brain/           base.py (interfeys), gemini.py, openai_compat.py, fallback.py
  store/           models.py (jadvallar), repos/*.py (har domen uchun), migrations/ (Alembic)
  classroom/       help.py (3 bosqichli yordam), lessons.py, quiz.py, stuck.py, report.py
  control/         client.py (Node), seats.py, events.py, guard.py (qulf qo'riqchisi), sessions.py
  school/          people.py, roles.py, timetable.py, relay.py, attendance.py, guests.py, alerts.py
  privacy/         retention.py, audit.py, consent.py
  bot/             app.py, middleware.py (rollar), handlers/{owner,office,control,school}.py
  account/         watcher.py (Telethon), replies.py
  web/             app.py, auth.py, routes/{teacher,student,admin}.py, templates/, static/
  desk/            terminal.py (dars terminali)
  health/          checks.py, report.py
  agent/           tools.py, loop.py, skills.py (kod yordamchisi, K-qatori)
vision/            alohida xizmat: rtsp.py, faces.py, persons.py, behaviour.py, api.py
tests/             unit/, integration/, contract/ (Node), fixtures/
deploy/            nssm/, systemd/, Caddyfile, backup.ps1, backup.sh
```

Qoidalar:
- Domen modullari (`classroom`, `control`, `school`) Telegram'ni ham, vebni ham bilmaydi. Ular faqat ma'lumot qaytaradi. Matnni `bot/` yoki `web/` yasaydi.
- Bazaga faqat `store/repos` orqali murojaat qilinadi. SQL boshqa joyga yozilmaydi.
- Tashqi xizmatlar (model, Node, Telegram) interfeys orqasida turadi. Testda ular soxtasi bilan almashtiriladi.

### 2.3 Jarayonlar (ishlab turgan dasturlar)

| Jarayon | Nima qiladi |
|---|---|
| `sia-web` | Dars sayti va o'qituvchi, zavuch, direktor sahifalari |
| `sia-bot` | Telegram bot, hisob kuzatuvi, rejali vazifalar (eslatma, kunlik hisobot, saqlash muddati) |
| `sia-desk` | Dars terminali. Faqat dars paytida, o'qituvchi kompyuterida ishlaydi |
| `sia-vision` | Video tahlil (4-bosqichdan boshlab, GPU'li serverda) |
| Node | Avvalgidek, alohida repozitoriyda |

Hammasi bitta bazadan foydalanadi. Bir-biri bilan baza va HTTP orqali gaplashadi.

---

## 3. Bosqichlar (K0–K7)

Har K-bosqich `SIA-ish-rejasi.md` dagi bosqichning kod qismi.

### K0 — Xatolar va asbob-uskunalar (2–3 kun, ish rejasidagi 0-bosqichdan oldin)
| ID | Ish | Tayyor belgisi |
|---|---|---|
| K0-1 ✅ | X1: `/yoz` reply'ni tuzatish. Har yuborilgan xabarning `message_id` si va kimdan kelgani saqlanadi. Reply topilmasa, javob yuborilmaydi va "kimga?" deb so'raladi | Test: A odamning xabariga reply qilinsa, javob A ga ketadi. Reply'siz va bir nechta odam bo'lsa, so'raladi |
| K0-2 ✅ | X2: quiz variantlari har safar aralashtiriladi, javob tekshiriladi va saqlanadi (yoki quiz faqat Node'da qoladi — qaror qilinadi) | Test: to'g'ri javobning o'rni o'zgarib turadi |
| K0-3 ✅ | X3, X5: `lesson_desk.py` `NazoratClient` dan foydalanadi, manzil va PIN `.env` dan olinadi | Node PIN bilan ishlaganda ham terminal ishlaydi |
| K0-4 ✅ | `logging`: `data\logs\sia-*.log`, kunlik rotatsiya. `print` faqat terminal interfeysida qoladi | Darsdan keyin jurnalda hodisalar va xatolar ko'rinadi |
| K0-5 ✅ | ruff, pytest, `pyproject.toml`, versiyasi qat'iy belgilangan bog'liqliklar (`requirements.lock`), GitHub Actions (lint va testlar) | PR ochilganda CI yashil bo'ladi |
| K0-6 ✅ | README: har jarayonni ishga tushirish, `.env` sozlamalari | Yangi odam README bo'yicha hammasini ishga tushira oladi |

K0 to'liq bajarilgan: PR #1 bilan `main` ga qo'shilgan, CI yashil.

### K1 — Sinov darsi uchun (ish rejasidagi 0-bosqich, 1 hafta)
Mavjud `web.py` ichida qilinadi. Hozircha FastAPI'ga ko'chirilmaydi, chunki dars oldidan katta o'zgarish xavfli.

| ID | Ish | Ish rejasidagi qadam |
|---|---|---|
| K1-1 | Hisoblarni ommaviy ochish va parollarni chop etish sahifasi | 0-1 |
| K1-2 | `work` jadvaliga `last_seen_at`; o'qituvchi jadvalida oxirgi faollik va "jim" belgisi | 0-2 |
| K1-3 | `classroom/stuck.py`: qiynalish qoidalari alohida modulda (bir xil xato 2 marta, jimlik, 3+ yordam), testlar bilan | 0-3 |
| K1-4 | O'qituvchi loginiga urinishlar cheklovi | 0-4 |
| K1-5 | `/teacher/hisobot` va CSV | 0-5 |
| K1-6 ✅ | Avtomatik saqlash: `student.html` kod o'zgargach `/api/s/<token>/save` ni chaqiradi, sahifa yopilayotganda `sendBeacon` | 0-10 |
| K1-7 ✅ | "Tekshirish": Python Web Worker ichida Pyodide bilan (10 soniya muhlat, har safar toza o'zgaruvchilar), HTML `sandbox` li `iframe` da. `work` jadvaliga `run_ok`, `run_output`, `run_at`; `POST /api/s/<token>/run`; o'qituvchi jadvalida "Tekshiruv" ustuni | 0-11 |
| K1-8 | Monaco va Pyodide'ni `web/static/` ga qo'yib, serverdan berish (CDN o'rniga) | 0-12 |
| K1-9 | `lessons` jadvaliga `hidden` ustuni; o'qituvchi sahifasida "Yashirish" tugmasi. Yashirilgan dars vazifa berish ro'yxatida va bola sahifasida chiqmaydi, `work` qatorlari o'chirilmaydi | 0-13 |

✅ — bajarilgan, `dars-sayti/saqlash-va-tekshirish` branch'ida (hali `main` ga qo'shilmagan). `input()` (D-5) va avtomatik tekshiruv bilan "Topshirdim" (D-4) K1 ga kirmaydi: ular sinov darsidan keyin qilinadi.

### K2 — Yadro qatlami (ish rejasidagi 1-bosqich bilan birga, 3 hafta)
Eng muhim texnik bosqich: undan keyingi hamma narsa shu qatlam ustiga quriladi.

| ID | Ish | Tayyor belgisi |
|---|---|---|
| K2-1 | `core/config.py`: barcha sozlamalar bitta `Settings` klassida. Ishga tushishda tekshiriladi va tushunarli xato beriladi | `os.environ` faqat `config.py` da qoladi (grep bilan tekshiriladi) |
| K2-2 | `core/db.py` + SQLAlchemy + Alembic. Hozirgi `classroom.db` jadvallari birinchi migratsiya bo'ladi | Eski baza ma'lumotini yo'qotmasdan ochiladi (eski bazaning nusxasida test qilinadi) |
| K2-3 | JSON fayllarni bazaga ko'chirish: `contacts`, `standing`, `character`, `memory`, `last_sender`, `owner`, offset fayllar. Bir martalik import skripti | `data\` da faqat baza, sessiya fayli va jurnallar qoladi. X6 yopiladi |
| K2-4 | `brain/`: provayder interfeysi; Gemini, OpenAI formati va Ollama; xato bo'lsa zaxira modelga o'tish. `chat.py` va `brain.py` birlashtiriladi | Gemini o'chirilgan holda test: javob Ollama'dan keladi |
| K2-5 | `control/client.py`: Node'ga yagona mijoz. `control/seats.py`: o'rinlar `seat-map.json` dan yoki bazadagi `hosts` jadvalidan olinadi, indeks bo'yicha hisoblanmaydi | X4 yopiladi. Shartnoma testi (`tests/contract`) bor |
| K2-6 | `control/sessions.py`: dars sessiyalari, tekshiruvlar, dars oxiri hisoboti | Ish rejasidagi 1-10 |
| K2-7 | `control/guard.py`: qulf qo'riqchisi. Node javob bermasa, `veyon-cli` orqali qulfni o'zi ochadi | Ish rejasidagi 1-7 |

### K3 — Veb qayta yoziladi (ish rejasidagi 2-bosqich, 2 hafta)
| ID | Ish | Tayyor belgisi |
|---|---|---|
| K3-1 | FastAPI ilovasi, Jinja2 shablonlari. Eski yo'llar (`/teacher`, `/kirish`, `/s/...`, `/api/s/...`) saqlanadi | Eski testlar yangi ilovada o'tadi (HTTP darajasida) |
| K3-2 | `web/auth.py`: server tomonidagi sessiyalar, muddat, chiqish, CSRF tokeni. `users` jadvali, umumiy parol o'rniga har o'qituvchiga alohida hisob | Chiqqandan keyin eski cookie ishlamaydi |
| K3-3 | Caddy orqali HTTPS, `/health`, xizmat fayllari (`deploy/`) | Ish rejasidagi 2-1, 2-6 |
| K3-4 | Zaxira skripti va tiklash qo'llanmasi | Ish rejasidagi 2-5 |
| K3-5 | `health/`: Node, disk, Telegram va baza tekshiruvi; kunlik hisobot | Ish rejasidagi 2-4 |

### K4 — Telegram qayta yoziladi (ish rejasidagi 3-bosqich boshida, 2 hafta)
| ID | Ish | Tayyor belgisi |
|---|---|---|
| K4-1 | aiogram 3: `bot/handlers/` ga bo'linadi (ega, mijozlar, nazorat). Hozirgi hamma buyruq saqlanadi | Har buyruq uchun test bor. `main()` 50 qatordan oshmaydi |
| K4-2 | Telethon kuzatuvchisi shu asyncio tsiklida ishlaydi. Oqim va navbat olib tashlanadi | Hisobdan javob yuborish avvalgidek ishlaydi |
| K4-3 | `bot/middleware.py`: rol tekshiruvi; `audit_log` jadvali | Ro'yxatda yo'q odamning buyrug'i rad etiladi va jurnalga yoziladi |
| K4-4 | Rejali vazifalar (APScheduler yoki asyncio): dars eslatmasi, kunlik hisobot, saqlash muddati | Rejali vazifa sinov vaqtida bir marta bajariladi, takrorlanmaydi |

### K5 — Maktab domeni (ish rejasidagi 3-bosqich, 3 hafta)
`school/people.py`, `roles.py`, `timetable.py` (`who_has_class`), `relay.py`. Har biri avval toza mantiq sifatida, testlari bilan yoziladi, keyin bot va vebga ulanadi.

Asosiy testlar:
- `who_has_class` uchun jadval testlari: almashtirish, smena, tanaffus, bayram kuni.
- `relay` uchun vaqtni soxtalashtiradigan testlar (`core/clock.py`): 2 va 4 daqiqadan keyingi eslatmalar.

### K6 — Video xizmati (ish rejasidagi 4–6-bosqichlar)
- `vision/` alohida jarayon bo'ladi. Unga tayyor vosita (Frigate yoki CompreFace) yoki o'zimizning modul qo'yiladi — tanlov P-4 sinovi natijasiga qarab.
- S.I.A va video xizmati o'rtasidagi shartnoma: `POST /events {camera, kind, confidence, at, clip_ref}`. S.I.A video xizmatining ichki ishini bilmaydi.
- Yuz shablonlari alohida shifrlangan jadvalda saqlanadi, kalit esa alohida faylda. Rozilik bo'lmasa, shablonni yozishning o'zi rad etiladi (bu `privacy/consent.py` dagi test bilan himoyalanadi).
- Har signal turi uchun avval faqat yozish rejimi ishlaydi. U sozlamadagi bayroq bilan yoqiladi.

### K7 — PostgreSQL va butun maktab (ish rejasidagi 7-bosqich)
- Alembic migratsiyalari PostgreSQL'da ishga tushiriladi. Ma'lumot ko'chirish skripti yoziladi, keyin solishtirish testi o'tkaziladi.
- `privacy/retention.py`: saqlash muddatlarini nazorat qiladigan rejali vazifa.
- Yuklama sinovi: 30 ta kamera hodisasi va 24 ta bola bir vaqtda.

### K-qatori — Kod yordamchisi (bo'sh vaqtda)
`agent/tools.py` (papka ro'yxati, o'qish, qidirish) → `agent/loop.py` (ko'pi bilan 8 qadam; yozish va buyruq faqat tasdiq bilan) → `agent/skills.py` (`skills\*.md`, `memory` dagi qoidalar shu yerga ko'chadi). Bot ham, sinf ham bu qatordan foydalanmaydi.

---

## 4. Har PR uchun "tayyor" talabi

1. Bitta qadam, bitta branch, bitta PR. PR'da faqat shu qadamga tegishli fayllar o'zgaradi.
2. Yangi mantiq uchun testlar yozilgan, eski testlar o'tadi, CI yashil.
3. Bazada o'zgarish bo'lsa, migratsiya bor va u eski bazaning nusxasida sinab ko'rilgan.
4. Yangi sozlama `config.py` va `.env.example` ga qo'shilgan.
5. Sinf kompyuterlariga tegadigan o'zgarish sinov kompyuterida tekshirilgan. Qulfda qolgan kompyuter yo'qligi qo'lda tekshirilgan.
6. Foydalanuvchiga chiqadigan matnlar qoidaga mos: o'zbekcha, ism va o'rin bor, IP yo'q, "kamerada bosh ko'rinmay qoldi".
7. Sir, PIN va shaxsiy ma'lumot kodga, testga va jurnalga tushmagan.

## 5. Testlash strategiyasi

| Daraja | Nima | Misol |
|---|---|---|
| Unit | Toza mantiq | `stuck`, `who_has_class`, `resolve_row`, baho formulasi, `camera_prompts` |
| Integratsiya | Haqiqiy SQLite (vaqtinchalik fayl), soxta model va soxta Node | Dars oqimi (hozirgi `test_class_app` kabi), hisobot |
| Shartnoma | S.I.A Node'dan kutgan maydonlar | Node javobining namunasi `tests/fixtures/node/*.json` da. Node o'zgarsa, namuna yangilanadi va test natijasi tekshiriladi |
| Qo'lda | Sinov kompyuterida | Blok, ochish, elektr o'chirib-yoqish. Har bosqich oxirida tekshiruv ro'yxati bo'yicha |

Qoplama maqsadi: domen modullari (`classroom`, `control`, `school`, `privacy`) uchun 80% va undan yuqori. Interfeys qismlarida (`bot`, `web`) asosiy yo'llar testlangan bo'lsa yetarli.

## 6. Xavflar

| Xavf | Chora |
|---|---|
| Qayta yozish jonli darsni buzadi | Qism-qism almashtirish; dars kunlari kod yangilanmaydi; har relizdan oldin teg qo'yiladi va orqaga qaytish yo'li bor |
| Bir kishi ko'p ishni ko'tara olmaydi | K0–K2 eng muhim, qolgani bosqichma-bosqich. Agent bilan ishlashda `CURSOR-NAZORAT.md` andozasi va 4-bo'limdagi "tayyor" talabi |
| Node o'zgaradi va S.I.A buziladi | Shartnoma testlari; Node ham gitda turadi va o'zgarishlari PR orqali o'tadi |
| Kutubxona versiyalari o'zgaradi | `requirements.lock`, yangilash alohida PR orqali qilinadi va CI'dan o'tadi |
| Ma'lumot migratsiyasida yo'qotish | Har migratsiyadan oldin zaxira olinadi, eski bazaning nusxasida sinaladi, ko'chirilgan yozuvlar soni solishtiriladi |
