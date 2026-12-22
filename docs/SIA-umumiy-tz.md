# S.I.A — umumiy texnik topshiriq (TZ)

Sana: 18.12.2026. Holat: yagona qoralama, egasi ko'rib chiqadi.
Fayl: `docs\SIA-umumiy-tz.md`

## 0. Bu hujjat haqida

Loyiha haqida oltita alohida hujjat bor edi. Ular har xil kunda yozilgan va ba'zi joylarda bir-biriga zid. Bu hujjat ularni bitta tizimga yig'adi: maqsad, qoidalar, hozirgi holat, modullar, bosqichlar va ochiq savollar. Tafsilotlar asl hujjatlarda qoladi, bu yerda ularga havola beriladi.

### 0.1 Manbalar va ustunlik tartibi

Hujjatlar bir-biriga zid kelsa, ro'yxatda yuqoridagisi ustun turadi:

| # | Hujjat | Nima haqida | Sana |
|---|---|---|---|
| 1 | Egasining eng oxirgi og'zaki qoidasi | Har qanday qoida | — |
| 2 | `sinf-boshqaruvi-qoidalari.md` | Sinfni boshqarish qoidalari (5-sinf darsidan keyin) | 17.12 |
| 3 | `docs\maktab-tizimi-tz.md` | Butun maktab tizimi (M0–M5), 16-bo'limda sinf paneli | 15–17.12 |
| 4 | `docs\nazorat-roadmap.md` | Sinf nazoratining texnik qadamlari (N0–N5) | 15.12 |
| 5 | `docs\CURSOR-NAZORAT.md` | Cursor uchun ish tartibi va tayyor so'rovlar | 15.12 |
| 6 | `kuzatish-reja.md` | Kuzatishning 3 bosqichli qisqa rejasi | 15.12 |
| 7 | `plan.txt` | Loyihaning boshlang'ich rejasi: kod yordamchisi va sinf sayti | 14–17.12 |

`sinf-boshqaruvi-qoidalari-before-panel-2026-12-17.md` — 2-hujjatning eski nusxasi. Unda yangi narsa yo'q, uni `arxiv\` papkasiga ko'chirsa bo'ladi.

## 1. Maqsad

S.I.A (Semi-Independent Assistant) — bitta egaga xizmat qiladigan yarim mustaqil yordamchi. U ish qiladi, gapirish bilan cheklanmaydi. Og'ir va qaytarib bo'lmaydigan har qanday ishdan oldin esa ruxsat so'raydi.

Loyihada beshta yo'nalish bor:

| Yo'nalish | Nima qiladi | Asosiy manba |
|---|---|---|
| **A. Kod yordamchisi** | Egasining loyihalarida o'qiydi, yozadi, test ishlatadi, uning uslubida ishlaydi | `plan.txt`, 0–9 bosqichlar |
| **B. Telegram yordamchisi** | Bot orqali maslahat beradi. Egasining shaxsiy hisobiga kelgan xabarlarni ko'rsatadi va qoidaga ko'ra javob yozadi | `plan.txt` ("Hisob yordamchisi") |
| **C. Sinf dars sayti** | Bolalar brauzerda kod yozadi. AI javobni darrov bermaydi, bosqichma-bosqich yo'l ko'rsatadi. O'qituvchi kim qiynalayotganini ko'radi | `plan.txt` ("Sinf", S1–S7) |
| **D. Sinf nazorati** | Kompyuter xonasi: Veyon orqali qulflash va ochish, kamera so'rovlari, quiz, boshqaruv paneli | 2-, 4-hujjatlar va 3-hujjatning 16-bo'limi |
| **E. Butun maktab** | Odamlar reyestri, dars jadvali, yuz bilan yo'qlama, begona odam, xulq signali, "bolani direktorga yubor" | `docs\maktab-tizimi-tz.md` |

Ustuvorlik: **C va D** hozir haqiqiy darsda ishlatilmoqda, shuning uchun ular birinchi. **E** faqat huquqiy hujjatlar tayyor bo'lgandan keyin boshlanadi (M0). **A** — alohida va sekinroq yo'nalish.

## 2. Umumiy qoidalar (hamma modulga)

Asl hujjatlardagi qoidalar bu yerda birlashtirildi. Ziddiyatlar 0.1-bo'limdagi tartib bo'yicha hal qilingan.

**Ruxsat va xavfsizlik**
1. Og'ir ishlar tasdiqsiz bajarilmaydi: o'chirish, git push, deploy, sirli kalit bilan ishlash, fayl yozish, xavfli buyruq, qulflash, ballarni tozalash, yangi guruh.
2. Kalit, parol va PIN faqat `.env` da turadi. Ular chatga, hujjatga, jurnalga va gitga yozilmaydi.
3. Telegram egasi faqat `TELEGRAM_OWNER_ID` dan olinadi. Botga birinchi yozgan odam ega bo'lib qolmaydi (18.12 da tuzatildi).
4. Muhim qarorni odam qiladi. Avtomatik jazo yo'q: S.I.A baho tushirmaydi, ota-onaga o'zi xabar yubormaydi, "aybdorlar" ro'yxatini tuzmaydi.

**Sinf kompyuterlari**

5. Kompyuter **hech qachon qulfda qolmaydi**. Har blokdan keyin ochilgani tekshiriladi. Server qayta yonganda hamma qulflar ochiladi, qo'lda qo'yilgani ham.
6. Ega so'ramasa, o'quvchi kompyuterida jarayon yoki brauzer to'xtatilmaydi va qayta ishga tushirilmaydi.
7. Dars o'rtasida ballar o'chirilmaydi. Har qanday tozalashdan oldin zaxira olinadi.
8. Ism kiritilmagan kompyuterga tegilmaydi: blok ham, xabar ham, baho ham yo'q.
9. Doim taqiqlangan sayt **faqat YouTube** (blok 1 daqiqa). Roblox faqat "O'yin yasash rejimi" da taqiqlanadi. Eski rejalardagi "TikTok/Roblox doim taqiq" qoidasi bekor qilingan.
10. Kamera bo'yicha blok **faqat so'rab** qo'yiladi: avval ega "ha" deydi. Xabar matni: **"kamerada bosh ko'rinmay qoldi"**. "Turdi" va "bosh kameradan yo'qoldi" iboralari ishlatilmaydi.
11. Xabarda o'quvchi ismi va o'rni yoziladi (`N-o'rin`), IP yozilmaydi. Har xabar bitta qisqa o'zbekcha qator.

**Ma'lumot va maxfiylik**

12. Yuz va video tashqi AI xizmatiga (Gemini va boshqalar) yuborilmaydi.
13. Yuzni tanish faqat yozma roziligi bor odamlar uchun ishlaydi. Kayfiyat aniqlash va yuz bo'yicha "ball" qo'yish yo'q.
14. Sinf kamerasi videoni saqlamaydi. Maktab kameralarida uzluksiz yozuv faqat NVR da bo'ladi. S.I.A faqat signal paytidagi qisqa lavhani saqlaydi (E moduli, M4).
15. Dars jurnalida bolaning ismi, paroli va shaxsiy chati saqlanmaydi.

**Ish uslubi**

16. Matnlar o'zbekcha (lotin), sodda va qisqa.
17. Har bosqich alohida ishlaydigan dastur bo'ladi. Bosqich sinovdan o'tmaguncha keyingisi boshlanmaydi.
18. Avval reja, keyin kod, keyin test, keyin commit.

## 3. Hozirgi holat (kod bilan tekshirildi, 18.12.2026)

### 3.1 S.I.A (Python, shu repozitoriy)

| Modul | Fayllar | Holat |
|---|---|---|
| Model ulanishi | `brain.py`, `chat.py` | ✅ Gemini ishlaydi. `brain.py` OpenAI formatidagi API'ni ham qo'llaydi (Ollama ham shu yo'l bilan ulanadi), `chat.py` esa faqat Gemini bilan ishlaydi |
| Terminal chat | `main.py`, `memory.py` | ✅ Oxirgi 20 xabar va "eslab qol" qoidalari |
| Telegram bot | `telegram_bot.py`, `standing.py`, `contacts.py`, `character.py` | ✅ Maslahat, avtojavob, `/xabar`, `/yoz`, `/sinf`, `/blok`, `/och`, kamera tugmalari |
| Shaxsiy hisob kuzatuvi | `account.py`, `account_login.py` | ✅ Telethon, `data\sia.session` |
| Dars sayti | `web.py`, `store.py`, `classroom.py`, `files.py`, `web\student.html` | ✅ 18.12 da to'liq sinaldi: kirish, 3 bosqichli yordam, «Ha» bilan yamoq, o'qituvchi jadvali. 22.12: avtomatik saqlash va «Tekshirish» (branch'da, `main` ga qo'shilmagan) |
| HTML quiz | `html_quiz.py` | ✅ 24 ta savol (`/q/<son>`). Variantlar aralashadi, javob serverda tekshiriladi va saqlanadi (K0-2) |
| Nazorat mijozi | `nazorat.py` | ✅ health, data, requests, events, lock, unlock, unlock-all, deny. Hodisalar `events` jadvaliga yoziladi |
| Dars terminali | `lesson_desk.py` | ✅ Darsni boshlash, joy almashdi, holat, hulq, kamera so'roviga ha/yo'q. Node'ga `NazoratClient` orqali, manzil va PIN `.env` dan (K0-3). Haqiqiy Node bilan hali sinalmagan |
| Kod vositalari, agent | `tools.py`, `agents.py` | ⬜ Fayllar bo'sh |
| Skill'lar | `skills\` | ⬜ Papka yo'q |
| Testlar | `tests\` | ✅ 57 ta test o'tadi (`.venv\Scripts\python -m pytest`). ruff va GitHub Actions (K0-5) |

18.12 da tuzatilganlari: Telegram egasi faqat `.env` dan olinadi; o'quvchi paroli va tokeni URL'da ko'rinmaydi; `.env.example` to'ldirildi; `data\lesson_journal.json` ignore'ga qo'shildi.

### 3.2 Nazorat serveri (Node, shu repozitoriyda emas)

Joyi: `C:\Users\Muhammad\html-quiz`, port 3010. Unda: quiz, kamera sahifasi, `/admin` va boshqaruv paneli (`panel.js`), `winwatch`, `focusquiz`, Veyon 4.9.7. To'liq tavsif — `maktab-tizimi-tz.md` 16-bo'lim.

Bu repozitoriydan tekshirib bo'lmaydi. 17.12 da topilgan va hali hal qilinmagan muammolar:
- `/api/admin/config` xato beradi (`k is not defined`), shuning uchun panel tugmalari sozlamani o'zgartira olmaydi.
- Server ishga tushganda PIN jurnalga yoziladi.
- "Dars tugadi" tugmasi `allowOnly` va `youtubeBlock` ni o'chirmaydi.
- Qo'lda qo'yilgan qulf server qayta yonganda ochilmaydi.
- `killEdge` yoqilgan.
- "Yangi guruh" oqimi yo'q.

### 3.3 Yo'q narsalar

Odamlar reyestri, rollar, maktab kameralari bilan ishlash, yo'qlama, doim yoqiq server, UPS, HTTPS, zaxira nusxa olish, ovoz.

## 4. Arxitektura

```
            Telegram (ega, keyin rollar)        O'qituvchi brauzeri, bolalar brauzeri
                      |                                   |
                      v                                   v
   +--------------- S.I.A (Python, "miya") --------------------------+
   | telegram_bot  web (8765)  lesson_desk  brain -> Gemini/OpenAI   |
   | store (SQLite: classroom.db)  journal  memory  nazorat (httpx)  |
   +-------------------------------|----------------------------------+
                                   | HTTP, x-pin
                                   v
              Node nazorat serveri (3010, "agent")
              quiz, panel, kamera sahifasi, winwatch, focusquiz
                                   | veyon-cli
                                   v
                     24 ta o'quvchi kompyuteri (user1–user24)

   Keyin (E): IP kameralar -> NVR -> video server (GPU) -> S.I.A
```

Arxitektura qarorlari:
- **Node agent bo'lib qoladi** (N2). U o'quvchi kompyuterlari va Veyon bilan ishlaydi. S.I.A esa qaror, hisobot, sozlama va ma'lumotni boshqaradi. Python'ga faqat soya rejimidan o'tgach ko'chiriladi.
- **Baza**: hozircha SQLite. Butun maktab ulanganda PostgreSQL'ga o'tiladi (M5). SQL faqat `store.py` ichida yoziladi.
- **Model** bitta funksiya orqasida turadi (`brain.ask`). Uni almashtirish uchun faqat `.env` ni o'zgartirish yetadi.
- **Sinf boshqaruvi terminalda olib boriladi** (`lesson_desk.py`). Telegram ham, Grok bot ham bunga ishlatilmaydi (2-hujjat, 0-qoida).
- Tafsilot: video server, tarmoq va VLAN, avtoyonish — `maktab-tizimi-tz.md` 6- va 8-bo'limlar.

## 5. Modullar bo'yicha talablar

### 5.1 A — Kod yordamchisi
- Vositalar: papka ro'yxati, fayl o'qish, matn qidirish. Yozish faqat diff ko'rsatilib, ruxsat olingandan keyin bo'ladi.
- Agent tsikli: maqsad → vosita → natija. Ko'pi bilan 8 qadam. Xato chiqsa to'xtaydi va xabar beradi.
- Skill'lar: `skills\coding.md` va `skills\projects.md` promptga qo'shiladi. Ega "bunday emas" desa, bu yangi qator bo'lib yoziladi. Hozirgi `memory.json` ("eslab qol") shu ishning boshlanishi, uni `skills\` bilan birlashtirish kerak.
- Qat'iy chegara: `.env`, kalitlar, `node_modules` va `.git` ga tegilmaydi.
- Zaxira model: kalit tugasa yoki internet bo'lmasa Ollama'ga avtomatik o'tadi.
- Ovoz: telefon brauzerida tugma bosiladi, Gemini Live javob beradi. Haqiqiy telefon raqami keyinroq.

### 5.2 B — Telegram yordamchisi
- Bot egaga maslahat beradi. Avtojavob har odam uchun alohida yoqiladi.
- Shaxsiy hisobga kelgan xabarni bot ko'rsatadi, lekin chat ochilmaydi va xabar o'qilmagan bo'lib qoladi. Ega xabarga reply qilib `/yoz` yozsa, javob uning hisobidan ketadi.
- Sinf dars sayti bilan aralashmaydi: bolalar egasining shaxsiy Telegramiga ulanmaydi.
- Keyin (M1-04): rollar va `/ulash KOD`. Ro'yxatda yo'q odam faqat oddiy suhbat qila oladi.

### 5.3 C — Sinf dars sayti
- Hisobni o'qituvchi ochadi. Bola `/kirish` sahifasida ism va parol bilan kiradi.
- Yordam uch bosqichda beriladi: 1) savol, 2) keyingi bitta qadam, 3) 5–10 qatorlik parcha. To'liq yechim faqat o'qituvchi ruxsat berganda ko'rsatiladi.
- «Ha» tugmasi tayyor parchani faylga yozadi. Bu bosish modelga so'rov yubormaydi.
- Cheklovlar: bir bolaga 10 daqiqada 8 ta yordam so'rovi va bir darsga 20 ta yordam.
- Dars materiali: o'qituvchi 1–3 ta faylni belgilaydi. `.env`, kalitlar va `node_modules` olinmaydi, sir bor fayl rad etiladi.
- **Bajarilishi kerak:**
  - Qiynalish belgisi to'liq bo'lsin: bir xil xato qaytsa, uzoq jim tursa, ko'p yordam so'rasa, tekshiruv yiqilsa. Hozir faqat "3+ yordam yoki xato bor" hisoblanadi.
  - O'qituvchi jadvalida "oxirgi faollik" ustuni bo'lsin.
  - O'qituvchi loginiga urinishlar cheklovi va cookie muddati qo'shilsin.
  - Bolaning kodi avtomatik saqlansin (hozir faqat «Yordam» bosilganda saqlanadi). Asl dars fayli hech qachon o'zgarmaydi.
  - «Tekshirish» tugmasi: kod bola brauzerida ishga tushadi (Python — Pyodide, HTML — sahifa ko'rinishi), natija va xato bolaga ham, o'qituvchi jadvaliga ham chiqadi.
  - Muharrir va Pyodide internetsiz ishlashi uchun serverning o'zidan berilsin.
  - Keyinroq: o'qituvchi yozgan avtomatik tekshiruvlar va «Topshirdim» tugmasi; `input()` uchun qiymat kiritish maydoni.
- Keyingi bosqichlar: S5 (RAG), S6 (server, HTTPS, zaxira nusxa), S7 (fine-tuning).

### 5.4 D — Sinf nazorati
To'liq talablar: `sinf-boshqaruvi-qoidalari.md` va `maktab-tizimi-tz.md` 16-bo'lim. Asosiylari:
- **Dars rejimi** dars boshida terminalda so'raladi. *Test* rejimida quizdan chiqqan bola 1 daqiqa bloklanadi. *Mavzu* rejimida faqat kuzatiladi.
- **Quiz oqimi**: 3 ta savol, keyin 2 daqiqa erkin vaqt (har bolaga alohida, burchakda kichik taymer bilan), keyin yana 3 ta savol. Erkin vaqtdan qaytganda 15 soniya muhlat beriladi.
- **Baho**: `max(1, min(9, round(to'g'ri / jami * 9)))`. Ish qilmagan bolaga 2. Eng yuqori baho 9, 10 qo'yilmaydi. CSV ustunlari `O'rin; Ism familiya; To'g'ri; Jami; Baho`, UTF-8 BOM bilan.
- **Boshqaruv paneli** tugmalari: hammasini blokla, hammasini och, test, qattiq rejim, erkin vaqt, YouTube bloki, kamera, xabarlar, o'yin yasash, IP tekshiruvi, baholar, yangi dars, dars tugadi, o'rinlar to'ri.
- **Kamera**: so'rov bosh 8 soniyadan ko'p ko'rinmasa yuboriladi. O'qituvchi joyida bo'lmasa so'rovlar to'xtaydi. Kamerasi yo'q o'rinlarni (21, 23, 24) qarshi kameralar ko'radi, lekin ular o'zi bloklamaydi. Ortiqcha so'rovlarga qarshi cheklovlar bor.
- **Elektr qaytganda**: hamma qulf ochiladi, rejimlar o'chiriladi, keyin "Davom ettiraymi?" deb so'raladi.
- **Bajarilishi kerak** (M1-09…M1-15):
  - `/sinf` rejimlarni ko'rsatsin.
  - Config xatosi tuzatilsin.
  - Elektr qaytgandan keyingi tiklanish talabga moslashtirilsin.
  - Xabarlarda IP o'rniga o'rin yozilsin.
  - "Dars tugadi" hamma rejimni o'chirsin.
  - "Yangi guruh" oqimi qo'shilsin.
  - "Faqat ruxsat etilgan sayt" rejimi uchun panelda tugma bo'lsin.

### 5.5 E — Butun maktab
To'liq talablar: `maktab-tizimi-tz.md` 3–5, 7–10-bo'limlar. Qisqacha:
- **Rollar**: direktor, zavuch, o'qituvchi, qorovul, IT admin. O'quvchilar tizim foydalanuvchisi emas.
- **Modullar**: odamlar reyestri, dars jadvali (`who_has_class`), yuz bilan yo'qlama (natija "keldi / noaniq / yo'q", yakuniy qarorni o'qituvchi qiladi), begona odam (qorovul → zavuch → direktor), xulq signali (faqat belgi, hukm emas), "bolani direktorga yubor", tizim sog'lig'i.
- **Huquqiy shartlar**: direktor buyrug'i, ota-ona va xodimlarning yozma roziligi, maxfiylik siyosati, ma'lumotlarning O'zbekistonda saqlanishi. Telegramga faqat matn va ichki havola yuboriladi.
- Bu hujjatlar tayyor bo'lmaguncha (M0-01) M2 va undan keyingi bosqichlar uchun kod yozilmaydi.

## 6. Ma'lumotlar

- Mavjud jadvallar (`classroom.db`): `lessons`, `students`, `work`, `events`.
- Rejadagilar: `sessions`, `session_students`, `checks` (N1); `people`, `roles`, `consents`, `timetable`, `attendance_*`, `face_templates`, `incidents`, `audit_log` (M1–M4).
- Saqlash muddatlari: hodisalar 90 kun, signal lavhalari 30 kun, yuz shablonlari odam maktabda bo'lgan davrda. Mehmon yozuvi muddati tugagach o'zi o'chadi.
- Gitga kirmaydi: `.env`, `data\*.session`, `classroom.db`, ro'yxatlar, `faces.json`, `photos\`, jurnallar (`.gitignore` da yozilgan).
- Zaxira nusxa: har kecha boshqa diskka, haftada bir marta tashqi diskka (S6 va M1-01 bosqichlarida).

## 7. Yagona bosqichlar ro'yxati

Bajarish tartibi bo'yicha. Har qadamning ID'si asl hujjatdagidek qoldirildi.

| # | Qadam | ID | Holat |
|---|---|---|---|
| 1 | Git, birinchi commit | N0-00 | ✅ |
| 2 | Node holati, blok/och, kamera ha/yo'q, hodisalar | N0-01…N0-05 | ✅ (S.I.A tomoni) |
| 3 | Eski webhook yo'lini o'chirish | N0-06 | ❓ Node'da tekshirish kerak |
| 4 | Dars sayti: proksi, o'qituvchi, bola, qiynalish ro'yxati | S1–S4 | ✅ |
| 5 | **Sinov darsi**: HTML vazifa, 24 ta hisob, xona manzili, port 8765 uchun firewall ruxsati | plan.txt | ⬜ **keyingi qadam** |
| 6 | Qiynalish belgisi va "oxirgi faollik" ustuni | C | ⬜ sinov darsidan oldin |
| 7 | Panel config xatosi, PIN jurnalga yozilishi, "Dars tugadi" | M1-10, M1-13, N2-03 | ⬜ |
| 8 | Elektr qaytganda toza tiklanish, qulf qo'riqchisi | M1-11, N3-05 | ⬜ |
| 9 | Xabarlarda ism va o'rin, `/sinf` rejimlarni ko'rsatadi | M1-09, M1-12 | ⬜ |
| 10 | Yangi guruh, panelda "ruxsat etilgan sayt" | M1-14, M1-15 | ⬜ |
| 11 | Dars sessiyalari va dars oxiri hisoboti | N1-01…N1-04 | 🟡 `lesson_desk.py` da qisman |
| 12 | Xavfsizlik: login cheklovi, cookie muddati, tunnel faqat dars paytida | N3-06 | 🟡 Telegram egasi qismi bajarilgan |
| 13 | Doim yoqiq server, avtoyonish, kunlik "ishlayapti" xabari | N3-04, M1-01 | ⬜ |
| 14 | RAG — dars parchalari | S5, N1-06 | ⬜ |
| 15 | Internetdagi server, HTTPS, zaxira nusxa | S6 | ⬜ |
| 16 | Maktab tayyorgarligi: hujjatlar, tarmoq inventarizatsiyasi, kameralar, server tanlash | M0-01…M0-04 | ⬜ |
| 17 | Reyestr, rollar, jadval, "direktorga yubor" | M1-03…M1-08 | ⬜ |
| 18 | Yo'qlama → begona odam → xulq → butun maktab | M2 → M3 → M4 → M5 | ⬜ M0-01 dan keyin |
| 19 | Fine-tuning | S7 | ⬜ ko'p darsdan keyin |
| 20 | Kod yordamchisi: vositalar, agent, skill'lar, loyihada ishlash, ovoz | plan 3–6, 8 | ⬜ alohida yo'nalish |

## 8. Hujjatlardagi ziddiyatlar va eskirgan joylar

Asl hujjatlarni shu ro'yxat bo'yicha yangilash kerak:

| # | Nima | Qayerda | To'g'risi |
|---|---|---|---|
| 1 | Kamera matni "bosh kameradan yo'qoldi" | `CURSOR-NAZORAT.md`, `nazorat-roadmap.md` (4-qoida, N0-03), `kuzatish-reja.md` | "kamerada bosh ko'rinmay qoldi" |
| 2 | TikTok/Roblox doim taqiqlangan | `kuzatish-reja.md`, N0-05 | Doim taqiqlangani faqat YouTube |
| 3 | Loyiha yo'li `D:\www\Projects\S.I.A` | `plan.txt`, `nazorat-roadmap.md`, `CURSOR-NAZORAT.md` | `D:\programming\python\Projects\SIA` |
| 4 | "Git yo'q" | `nazorat-roadmap.md` (Hozirgi holat, 10-xavf) | Git bor, N0-00 bajarilgan |
| 5 | O'qituvchi kompyuteri `.104` | `maktab-tizimi-tz.md` 2-bo'lim | 17.12 da `.115`. Har darsda tekshiriladi |
| 6 | `.111` da RDP ochiq, `.117` — Veyon'siz qurilma | `maktab-tizimi-tz.md` 2-bo'lim, M0-02 | 17.12 da `.111` = 21-o'rin, `.117` = 10-o'rin. IP'lar DHCP orqali o'zgaradi, shuning uchun inventarizatsiya MAC va hostname bo'yicha qilinishi kerak |
| 7 | Telegram egasi xavfi | `nazorat-roadmap.md` 7-xavf, N3-06 | 18.12 da tuzatilgan |
| 8 | `requirements.txt` da httpx yo'q | `nazorat-roadmap.md` 11-xavf | Qo'shilgan |
| 9 | Sinf ro'yxatlari bo'sh | `plan.txt` | `data\rosters-7T-2026-12-17.json` bor |
| 10 | Telegramda `/sinf`, `/blok`, `/och` — asosiy yo'l | `nazorat-roadmap.md` N0 | Dars paytida asosiy yo'l terminal (`lesson_desk.py`). Telegram buyruqlari zaxira sifatida qoladi |
| 11 | `README.md` faqat terminal chatni tushuntiradi | `README.md` | ✅ K0-6 da yangilangan: har jarayon va `.env` sozlamalari yozilgan |

## 9. Ochiq savollar (egaga)

Hammasi bir joyga yig'ildi. Batafsil savollar `maktab-tizimi-tz.md` 14-bo'limida.

1. **Sinov darsi**: qachon bo'ladi, qaysi sinfda? 24 ta hisobni kim ochadi?
2. **killEdge** va **snaps** (kamera suratlari): o'chirilsinmi yoki qolsinmi?
3. **Maktab kameralari va NVR**: nechta, qaysi tarmoqda, RTSP yoki ONVIF bormi?
4. **Server**: yangi olinadimi yoki bor kompyuter ishlatiladimi? Windows yoki Linux? UPS bormi?
5. **Telegram**: direktor va zavuchda akkaunt bormi? Rasm yuborilsinmi yoki faqat matn?
6. **Huquqiy masalalar**: yurist kim? Hududiy bo'limdan ruxsat kerakmi? `faces.json` uchun yozma rozilik olinganmi?
7. **Model**: sinf uchun qaysi pullik yoki ochiq model ishlatiladi? Bepul Gemini sinfga yetmaydi.
8. **Yordam**: loyihani bir kishi qiladimi yoki yordamchi bormi?

## 10. Ish tartibi

1. Qadam tanlanadi (7-bo'lim). Cursor yoki boshqa agentga `CURSOR-NAZORAT.md` dagi andoza bo'yicha beriladi.
2. Avval reja ko'rsatiladi, ega "ha" desa kod yoziladi. Faqat qadamda ko'rsatilgan fayllarga tegiladi.
3. Testlar ishga tushiriladi: `.venv\Scripts\python -m unittest discover -s tests`.
4. Bloklash va ochish faqat sinov kompyuterida sinaladi. Node dars paytida qayta yoqilmaydi.
5. Sinovdan o'tsa commit qilinadi va keyingi qadamga o'tiladi. O'tmasa oldingi commit'ga qaytiladi.
6. Qoida o'zgarsa, avval `sinf-boshqaruvi-qoidalari.md` yangilanadi, keyin shu hujjat.
