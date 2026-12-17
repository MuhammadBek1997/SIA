# S.I.A - nazorat yo'l xaritasi (N0-N5)

Sana: 15.12.2026. Muallif: S.I.A jamoasi (Muhammad uchun).
Bu hujjat `kuzatish-reja.md` (3 bosqichli umumiy reja) ning texnik davomi: sinf nazorat tizimini S.I.A ichiga qadam-baqadam qo'shish.

## Maqsad (Muhammadning so'zlari)

S.I.A bolalarga dars o'tishda reja bo'yicha yordam beradi, kelajakda to'liq nazorat dasturi bo'ladi. Kamera orqali bolalarni kuzatadi, keyinroq fe'l-atvorni ham nazorat qilamiz.

## Qoidalar (hamma qadamga tegishli)

1. Kompyuter hech qachon qulfda qolmaydi. Har bloklashdan keyin ochilganini tekshiramiz.
2. O'quvchi kompyuterida jarayon o'ldirilmaydi. Faqat Muhammad so'rasa.
3. Kamera bo'yicha bloklash faqat o'qituvchining "ha" deganidan keyin.
4. Kamerada bosh ko'rinmasa: "bosh kameradan yo'qoldi". "Turdi" deb yozmaymiz.
5. Video va yuz rasmi saqlanmaydi. Faqat hodisa (nima, qachon, kimda) saqlanadi.
6. Avtomatik jazo yo'q. S.I.A taklif qiladi, qaror o'qituvchida.
7. Har qadam alohida ishlaydigan dastur bo'ladi (plan.txt "Ish tartibi").
8. Parol, kalit, PIN chatga va gitga yozilmaydi. Faqat .env da.

## Hozirgi holat

### S.I.A (Python 3.11, D:\www\Projects\S.I.A)
- `sia\telegram_bot.py`: Telegram bot. Xabarlarni getUpdates bilan oladi, bitta tsikl. Faqat oddiy xabar (message) o'qiladi, tugmali javob (callback_query) hali yo'q. Egasi (owner) boshqaradi, boshqalar Gemini bilan oddiy suhbat qiladi.
- `sia\web.py`: dars sayti (port 8765). O'qituvchi paroli bilan kirish, dars yaratish, o'quvchi yaratish, o'quvchi sahifasi (web\student.html), yordam so'rovi, "Ha" bilan yamoq.
- `sia\store.py`: SQLite (data\classroom.db). Jadvallar: lessons, students, work. `_migrate` ichida yangi jadval qo'shish oson.
- `sia\classroom.py`: bolalar uchun AI yordamchi (Gemini). Qadam 1 savol beradi, 2 keyingi qadamni aytadi, 3 kichik kod ko'rsatadi.
- `sia\html_quiz.py`: 24 ta HTML savol (/q/<son> sahifasi).
- `sia\brain.py`, `chat.py`, `journal.py`, `standing.py`, `account.py`: model, suhbat, dars jurnali (ismsiz), doimiy javoblar, Telegram hisob kuzatuvi (Telethon).
- `tests\`: unittest, soxta serverli oqim testi bor (test_class_app.py). Nazorat testlarini shu uslubda yozamiz.
- plan.txt: S1-S4 tayyor, S5 (RAG, dars parchalari) hali yo'q.
- Git yo'q. Nusxa saqlanmaydi.

### Nazorat tizimi (Node, C:\Users\Muhammad\html-quiz, port 3010)
- `server.js`: o'quvchi sahifasi (/, game.html), kamera sahifasi (/?cam=1), admin (/admin), API.
- Admin API (sarlavha x-pin yoki o'qituvchi IP si): /api/admin/data, config, lock {ip,minutes}, unlock, unlock-all, requests, proxymap, camsnap, launch, launch-all.
- O'quvchi kompyuteridan keladigan so'rovlar: /api/ping, /api/name, /api/cam, /api/standup (bosh yo'q), /api/win (faol oyna nomi), /api/answer.
- Veyon: veyon-cli (feature start/stop ScreenLock, StartApp). 24 ta IP hosts.json da, kamera xaritasi cameraproxy.json da.
- `notify.js`: imzolangan webhook (camera_lock_request, camera_lock, site_lock). Hozir xabar webhook orqali Grok Bot chatiga boradi, S.I.A ga emas.
- `winwatch-agent.ps1`: har 2 soniyada faol oyna nomini yuboradi. YouTube, TikTok, Roblox, o'yin saytlari bo'lsa 1 daqiqa blok.
- Holat data.json da saqlanadi. Ko'p *-before-*.js/html nusxalar bor (e'tibor bermaymiz).

### Muhim: ikkalasi hozir bir-biridan bexabar
S.I.A nazorat tizimini ko'rmaydi. Kamera so'rovi webhook orqali boshqa botga ketadi. Birinchi vazifa: S.I.A ni shu tizimga ulash (N0).

## Arxitektura qarori

- **Node = "agent"** (kuzatuvchi servis): o'quvchi kompyuterlari bilan gaplashadi, Veyon bilan blok qiladi.
- **S.I.A = "miya"**: Telegram, dars rejasi, hisobot, ma'lumotlar bazasi, qoidalar.
- Aloqa: S.I.A -> Node: HTTP (httpx). Node ning API sini hujjatlashtiramiz va testlaymiz (N2-01).

---

## N0 - S.I.A Node bilan gaplashadi

Maqsad: hozirgi ishlayotgan tizimga tegmasdan, S.I.A Telegram orqali holatni ko'radi, blok qiladi va kamera so'rovlariga "ha/yo'q" oladi.

### N0-00 Tayyorgarlik (kod yozilmaydi)
- Maqsad: xavfsiz boshlash.
- Qilinadi: S.I.A papkasida `git init` va birinchi commit (.gitignore tayyor). html-quiz papkasidan server.js, notify.js, admin.html, game.html, hosts.json nusxasini `html-quiz\arxiv\2026-12-15` ga qo'yish.
- Tekshiruv: `git status` toza, `git log` da 1 ta commit, .env va data\*.session gitda yo'q.

### N0-01 S.I.A Node holatini o'qiydi
- Maqsad: Telegramda `/sinf` desa: nechta kompyuter ulangan, nechtasi bloklangan, kamera yoqilganmi.
- Fayllar: yangi `sia\nazorat.py` (NazoratClient: health, data, requests), `sia\telegram_bot.py` (/sinf buyrug'i, faqat owner), `.env.example` (NAZORAT_URL, NAZORAT_PIN), yangi `tests\test_nazorat.py`.
- Eslatma: S.I.A va Node bir kompyuterda bo'lsa 127.0.0.1 o'qituvchi IP si hisoblanadi, PIN kerak bo'lmaydi. Baribir PIN ni .env dan o'qiymiz (keyin boshqa kompyuterga ko'chamiz).
- Tekshiruv: `/sinf` -> "17/24 ulangan, 0 bloklangan". Node o'chiq bo'lsa -> "Nazorat serveri javob bermayapti" (bot yiqilmaydi). Test o'tadi.

### N0-02 Blok va ochish buyruqlari
- Maqsad: `/blok 192.168.0.105 1` (yoki ism bilan), `/och 192.168.0.105`, `/och hammasi`.
- Fayllar: `sia\nazorat.py` (lock, unlock, unlock_all), `sia\telegram_bot.py`.
- Qoida: blokdan keyin (daqiqa + 15 soniya) S.I.A `/api/admin/data` ni tekshiradi. Hali qulfda bo'lsa o'zi unlock chaqiradi va Muhammadga aytadi. Server bloklashni 0.2-10 daqiqa bilan cheklaydi.
- Tekshiruv: faqat sinov kompyuterida (o'quvchida emas): /blok 1 daqiqa -> qulflandi -> o'zi ochildi. "/och hammasi" hamma qulfni oladi.

### N0-03 Kamera so'rovi Telegramda (ha/yo'q)
- Maqsad: `camera_lock_request` S.I.A botiga tugma bilan keladi: [Ha, 1 daqiqa] [Yo'q].
- Qanday: S.I.A har 3 soniyada `GET /api/admin/requests` ni so'raydi (Node ga tegmaydi). Takrorlanmasligi uchun (ip, req.t) eslab qolinadi. 90 soniyadan eski so'rov so'ralmaydi.
- Matn: "Ali (192.168.0.105): bosh kameradan yo'qoldi (8 soniya). 1 daqiqa bloklaymizmi?" Sabab kodini matnga o'giramiz: turdi -> "bosh kameradan yo'qoldi", alangladi -> "bosh yon tomonga burildi", proxy -> "qarshi kamerada o'rnida ko'rinmadi".
- Fayllar: `sia\telegram_bot.py` (callback_query ni o'qish: hozir faqat message o'qiladi; callback faqat owner dan qabul), `sia\nazorat.py`.
- DIQQAT: telegram_bot tsikli bitta oqimda. Gemini javobi kutilsa so'rov kechikadi. So'rovni tekshirish alohida oqimda (thread) bo'lsin (account.start_watcher kabi).
- "Yo'q" bosilsa: so'rov yopiladi (S.I.A qayta so'ramaydi). Node da "rad" yo'q, shuning uchun N0-04 da qo'shamiz.
- Tekshiruv: sinov kamerasida boshni 8+ soniya yopish -> 5 soniyada Telegramda tugmali xabar. "Ha" -> 1 daqiqa blok -> o'zi ochiladi. "Yo'q" -> blok yo'q. Boshqa odam tugmani bosolmaydi.

### N0-04 Node: hodisalar jurnali va "rad" (kichik o'zgarish)
- Maqsad: S.I.A hamma hodisani yo'qotmay olsin: so'rov, blok, sayt bloki, ochilish, ulanish uzildi.
- Fayllar (Node): `server.js` (oldin nusxa!): `ev(kind, student, detail)` funksiyasi -> `events.jsonl` + xotirada oxirgi 500 ta, `GET /api/admin/events?after=ID`, `POST /api/admin/deny {ip}` (s.req = null). Rasm yoki video yo'q: faqat ip, ism, tur, sabab, vaqt.
- Tekshiruv: curl bilan events ro'yxati chiqadi, har hodisaning o'sib boruvchi id si bor. Eski o'yin va admin sahifa avvalgidek ishlaydi.

### N0-05 S.I.A hodisalarni bazaga yozadi va xabar beradi
- Maqsad: sayt bloki ("Ali YouTube ochdi, 1 daqiqa bloklandi"), uzilish va boshqa hodisalar Telegramga keladi va classroom.db ga yoziladi.
- Fayllar: `sia\store.py` (jadval `events`: id, node_id, at, kind, ip, student_name, detail), `sia\nazorat.py` (events o'qish, oxirgi id ni `data\nazorat_offset.txt` da saqlash, telegram_offset kabi), `.gitignore` (yangi data fayl).
- Tekshiruv: sinov kompyuterida YouTube ochilsa -> Telegram xabari va `events` jadvalida qator. S.I.A qayta yoqilsa eski hodisalar takrorlanmaydi.

### N0-06 Eski webhook yo'lini o'chirish
- Maqsad: bir hodisa ikki joyga (S.I.A va eski bot chati) bormasin.
- Fayllar: `notify.js` ga bayroq (masalan, `webhook-off.flag` fayli bor bo'lsa send() hech narsa yubormaydi). Webhook manzili va sir fayli o'chirilmaydi, faqat yuborish to'xtatiladi.
- Bir hafta ikkalasi parallel ishlaydi, keyin bayroq qo'yiladi.
- Tekshiruv: bayroq bor -> hodisa faqat S.I.A ga boradi. Bayroqni olib tashlasak eski yo'l qaytadi.

---

## N1 - Dars rejimi

Maqsad: S.I.A darsni biladi: dars boshida tekshiradi, dars oxirida hisobot beradi, hammasi classroom.db da.

### N1-01 Dars sessiyasi jadvallari
- Fayllar: `sia\store.py` (`_migrate` ga CREATE TABLE IF NOT EXISTS): `sessions` (id, title, lesson_id NULL, started_at, ended_at, note), `session_students` (session_id, student_name, ip, score, locks, head_missing, site_blocks, help_count), `checks` (session_id, at, online, total, no_name, cam_closed, text). `events` ga `session_id` ustuni (ALTER, mavjud usul kabi).
- Funksiyalar: start_session, end_session, add_check, session_report. Hozirgi jadvallar (lessons, students, work) o'zgarmaydi.
- Tekshiruv: tests\ ichida yangi test o'tadi; eski testlar ham o'tadi; classroom.db eski ma'lumot bilan ochiladi.

### N1-02 /dars boshla: dars boshidagi tekshiruv
- Maqsad: `/dars boshla 5-sinf HTML` (yoki lesson id) -> sessiya ochiladi va tekshiruv hisoboti keladi: nechta kompyuter ulangan, nechtasida ism yo'q, nechtasida kamera oynasi yopiq (cam.t eski), kim qulfda.
- Fayllar: `sia\lesson_mode.py` (yangi), `sia\telegram_bot.py`.
- Tekshiruv: Telegramda "17/24 ulangan; ism yo'q: 3; kamera yopiq: 5 (IP lar)". Natija checks jadvalida. Hech qanday kompyuterga tegilmaydi.

### N1-03 Reja bilan bog'lash
- Maqsad: sessiya dars rejasiga (lessons jadvali: mavzu, vazifa) bog'lanadi. Bolalar yordam so'raganda classroom.py shu mavzuni biladi (context allaqachon beriladi). Teacher sahifasida "faol dars" ko'rinadi.
- Fayllar: `sia\store.py` (active_session), `sia\web.py` (/teacher sahifasiga bir qator), `sia\classroom.py` (o'zgarishsiz yoki faqat context).
- Tekshiruv: /dars boshla 3 -> /teacher da "Faol dars: <nomi>". Bola yordam so'rasa jurnalga (ismsiz) shu mavzu yoziladi.

### N1-04 /dars tugat: dars oxiri hisoboti
- Maqsad: har o'quvchi bo'yicha: necha marta bosh kameradan yo'qoldi, qaysi sayt bloklandi, quiz bali (Node data dan), yordam so'rov soni va "qiynalgan" belgisi (store.stuck). Ism bo'yicha students jadvali bilan bog'lanadi (topilmasa faqat Node ismi).
- Qoida: shu paytda hamma qulf ochilganini tekshiradi; qulf bor bo'lsa ochadi va aytadi.
- Fayllar: `sia\lesson_mode.py`, `sia\store.py` (session_report).
- Tekshiruv: Telegramda qisqa hisobot (10-15 qator). `/hisobot` oxirgi darsni qayta ko'rsatadi. Baza yozuvi bor. Video/rasm yo'q.

### N1-05 Dars oldidan eslatma (ixtiyoriy)
- Maqsad: dars jadvali (hafta kuni + vaqt + sinf + dars). Dars boshlanishidan 5 daqiqa oldin: "Dars: 5-sinf HTML. /dars boshla?" Avtomatik boshlanmaydi.
- Fayllar: `sia\store.py` (`schedule` jadvali), `sia\lesson_mode.py`.
- Tekshiruv: sinov jadvali 2 daqiqadan keyinga qo'yiladi -> eslatma keladi, ikkinchi marta takrorlanmaydi.

### N1-06 Dars parchalari (plan.txt S5 bilan birga)
- Maqsad: RAG: belgilangan dars parchalari yordam javobiga qo'shiladi. Faqat Muhammad belgilagan fayllar.
- Fayllar: `sia\files.py` (read_lesson_file allaqachon fayl himoyasi bilan bor), `sia\classroom.py` (context).
- Tekshiruv: bola savol berganda javobda shu darsning parchasiga tayanadi; .env va maxfiy fayllar o'qilmaydi (test_class_app dagi himoya testi o'tadi).

---

## N2 - Nazorat mantig'i: Node da qoladimi yoki Python ga o'tadimi?

### Tavsiya: **Node ni agent sifatida saqlaymiz**, S.I.A faqat qaror, hisobot, sozlama va ma'lumotni oladi.

Sabablari:
1. Node hozir ishlayapti va darsda sinalgan. Qayta yozish xavfi: bola kompyuterlari qulfda qolishi.
2. O'quvchi kompyuterlari har bir necha soniyada ping, kamera va oyna so'rovi yuboradi (24 ta). Node bunga mos. S.I.A web.py esa oddiy ThreadingHTTPServer, bu yuk uchun mo'ljallanmagan.
3. Veyon chaqiruvi ikkala tilda ham bir xil (jarayon ishga tushirish), Python bunda tezlik bermaydi.
4. game.html (48 KB), savollar, kamera sahifasi Node ga bog'langan. Ko'chirish katta ish, foydasi kam.
5. Python ga faqat o'zgarib turadigan qism ko'chadi: qoidalar, hisobot, jadval, xabar. Shu qism N0-N1 da allaqachon S.I.A da.

Keyinroq (1 oydan keyin), Node doim barqaror bo'lmasa, kamera/oyna qarorlarini Python ga "soya rejimida" ko'chirish mumkin: ikkalasi hisoblaydi, natija solishtiriladi, faqat keyin almashtiriladi (N2-05).

### N2-01 Node API shartnomasi
- Fayllar: `docs\nazorat-api.md` (marshrutlar, maydonlar, misol javoblar), `tests\test_nazorat_contract.py` (soxta Node bilan: S.I.A kutgan maydonlar bor).
- Tekshiruv: Node o'zgarsa (maydon nomi) test qizaradi.

### N2-02 Sozlamalar S.I.A da, rejim tugmasi
- Maqsad: taqiqlangan saytlar ro'yxati, bloklash daqiqasi, "kuzatish / bloklash" rejimi S.I.A da saqlanadi (`nazorat_config` jadvali) va /api/admin/config orqali Node ga yuboriladi. Kuzatish rejimida Node faqat hodisa yozadi, bloklamaydi.
- Fayllar: `sia\store.py`, `sia\nazorat.py`, Node `server.js` (SITE_RE ni config dan olish; hozir kodda qattiq yozilgan; `observeOnly` bayrog'i).
- Tekshiruv: /rejim kuzatish -> YouTube ochilsa blok yo'q, faqat xabar. /rejim bloklash -> blok bor.

### N2-03 Node ni tozalash (xavfsizlik)
- PIN va TEACHER_IPS ni koddan olib .env/config ga (Node: process.env). PIN ni jurnalga yozmaslik. webhook manzilini ham shu yerga.
- *-before-* nusxalarni o'chirmasdan `arxiv\` ga ko'chirish (o'chirish faqat Muhammad "ha" desa).
- Tekshiruv: server yangi PIN bilan ishlaydi, eski PIN rad etiladi, S.I.A yangi PIN ni oladi.

### N2-04 Kamera suratlari (snaps) siyosati
- Hozir /api/admin/camsnap bir martalik surat saqlaydi (snaps\*.jpg). Qoida "yuz rasmi saqlanmaydi" ga zid. Variant: funksiyani o'chirish yoki suratni 24 soatdan keyin o'zi o'chirish va faqat o'qituvchi so'raganda.
- Mavjud suratlarni Muhammad ruxsatisiz o'chirmaymiz.
- Tekshiruv: snaps papkasi yangilanmaydi (yoki 24 soatdan eski fayl yo'q).

### N2-05 (ixtiyoriy) Qarorlarni Python ga ko'chirish
- Faqat Node ishonchsiz bo'lsa. Soya rejimi, keyin almashtirish. Boshlashdan oldin Muhammad bilan qaror.

---

## N3 - Mustahkamlash

### N3-01 Kamera oynasi yopilsa
- Maqsad: kamera oynasi yopildi/kichraydi (cam.t 15 soniyadan eski, kompyuter esa ulangan) -> Telegramda "Ali: kamera oynasi ochiq emas. Qayta ochaymi?" [Ha] bosilsa Veyon orqali faqat kamera sahifasi ochiladi.
- Fayllar: Node `server.js` (/api/admin/cam-open: StartApp, jarayon o'ldirilmaydi), `sia\nazorat.py`, `telegram_bot.py`.
- Tekshiruv: sinov kompyuterida kamera oynasini yopish -> 20 soniyada xabar -> "Ha" -> oyna qaytadi, boshqa oynalar yopilmaydi.

### N3-02 Kompyuterlar ro'yxatini o'zi topish
- Maqsad: hosts.json qo'lda. S.I.A tarmoqni (veyon networkobjects list + ping 192.168.0.x) tekshiradi, yangi/yo'qolgan kompyuterni aytadi, Muhammad tasdiqlaydi. Baza: `hosts` (ip, label, room, seat, active).
- Fayllar: `sia\hosts.py`, Node (`/api/admin/hosts` yozish), `telegram_bot.py`.
- Tekshiruv: sinov IP qo'shilsa "yangi kompyuter: 192.168.0.xxx. Qo'shaymi?" -> "ha" -> hosts.json yangilanadi. Tasdiqsiz hech narsa o'zgarmaydi.

### N3-03 winwatch agent sog'lig'i
- Maqsad: /api/win dan oxirgi xabar (s.win.t) 10 soniyadan eski bo'lsa: "Ali kompyuterida oyna kuzatuvchisi ishlamayapti". Qayta o'rnatish faqat "ha" bilan (deployagent.js usuli).
- Tekshiruv: agentni to'xtatib (sinov kompyuterda) xabar keladi.

### N3-04 Doim yoqiq kompyuter
- Maqsad: Node + S.I.A o'qituvchi noutbukidan alohida, doim yoqiq kompyuterga ko'chadi.
- Qilinadi: ikkala dastur Windows ishga tushirishda avtomatik yonadi (Task Scheduler, yiqilsa qayta yonadi), kompyuterga doimiy IP (router da DHCP band), studentUrl va winwatch URL shu IP ga o'zgaradi, kuniga bir marta data.json va classroom.db nusxasi, kuniga bir marta "tizim ishlayapti" xabari.
- Tekshiruv: kompyuter qayta yoqilsa 2 daqiqada hammasi o'zi ishga tushadi, /sinf ishlaydi.

### N3-05 "Hech qachon qulfda qolmasin" qo'riqchi
- Maqsad: Node yiqilsa ham o'quvchi qulfda qolmasin. S.I.A /health ni tekshiradi; 60 soniya javob bo'lmasa va oxirgi holatda qulf bo'lsa, veyon-cli bilan to'g'ridan-to'g'ri `feature stop <ip> ScreenLock` chaqiradi va Muhammadga aytadi. Node yoqilganda ham o'tgan muddatli qulflarni ochadi.
- Tekshiruv: sinov kompyuterni bloklab, Node ni (faqat sinovda, Muhammad o'zi) to'xtatish -> 1-2 daqiqada qulf ochiladi.

### N3-06 Xavfsizlik
- S.I.A teacher login: urinishlar cheklovi, sessiya muddati; Telegram owner ni faqat .env dagi TELEGRAM_OWNER_ID dan olish (hozir egasi bo'lmasa birinchi yozgan odam owner bo'ladi). Ommaviy tunnel (trycloudflare) faqat dars paytida yoqiladi. Node admin API ni faqat sinf tarmog'idan.
- Tekshiruv: noto'g'ri parol 5 marta -> vaqtincha rad. Boshqa odam /blok yoza olmaydi.

---

## N4 - Butun maktab

Oldindan shart: direktor roziligi + ota-onalarga yozma xabar (kamera bor, video saqlanmaydi). Bularsiz kod yozmaymiz.

### N4-01 Xonalar va sinflar
- Baza: `rooms` (id, name, node_url, node_pin_ref), `groups` (sinf nomi, room). Har kompyuter xonasida o'zining kichik Node agenti va Veyon. S.I.A markaziy, agentlar ro'yxati bor. Sabab: har xonaning tarmog'i va Veyon kaliti alohida.
- Tekshiruv: 2 ta xona (haqiqiy + sinov) ro'yxatda, /sinf <xona> ikkalasini ko'rsatadi.

### N4-02 Rollar
- Baza: `users` (telegram_id, ism, rol: admin / o'qituvchi / direktor), `user_rooms`. Telegram da hozir owner va "boshqalar (Gemini suhbat)" bor, uchinchi toifa: o'qituvchi. O'qituvchi faqat o'z xonasini boshqaradi. Direktor faqat hisobotni ko'radi.
- Veb: bitta umumiy parol o'rniga shaxsiy kirish.
- Tekshiruv: sinov o'qituvchi boshqa xonani blok qilolmaydi (rad xabari). Direktor /blok ni ishlatolmaydi.

### N4-03 Hodisani to'g'ri o'qituvchiga yo'naltirish
- Kamera so'rovi, sayt bloki, qulf qolish ogohlantirishi: faqat shu xona o'qituvchisiga. Javob bermasa (2 daqiqa) so'rov o'z-o'zidan yopiladi, blok bo'lmaydi.
- Tekshiruv: xona A hodisasi xona B o'qituvchisiga bormaydi.

### N4-04 Direktor hisoboti
- Haftalik qisqa hisobot: xonalar bo'yicha darslar soni, ulanish foizi, hodisa soni (ismsiz, umumiy).

### N4-05 Ma'lumot siyosati
- Hodisalar 90 kunda o'chadi. Ota-ona so'rasa bolaning yozuvlari o'chiriladi (`/unut_bola` buyrug'i). Xona eshigida "kamera ishlaydi, video saqlanmaydi" yozuvi.

### N4-06 Pilot
- Xonalar bittalab ulanadi. Har xona 1 hafta "kuzatish" rejimida (N2-02), keyin o'qituvchi bilan bloklash yoqiladi.

---

## N5 - Fe'l-atvor kuzatuvi (keyin)

### Maxfiylik chegaralari (kod yozishdan oldin yoziladi va imzolanadi)
1. Oldindan ota-ona va direktor roziligi. Rozilik bo'lmagan bola kuzatilmaydi.
2. Faqat hodisalar: nima, qachon, kimda, necha marta. Video, rasm, yuz ma'lumoti saqlanmaydi.
3. Yuzni tanish yo'q. Kayfiyat/his aniqlash yo'q. Gemini ga rasm yuborilmaydi.
4. Kamera tahlili faqat bola brauzerida; serverga faqat "ha/yo'q" ma'lumot ketadi (hozirgi usul kabi).
5. Qaror o'qituvchida. Avtomatik jazo, baho tushirish, ota-onaga o'zi xabar yuborish yo'q.
6. Til neytral: "bosh kameradan 5 marta yo'qoldi", "yaramas bola" emas.
7. Muddat: 90 kun, keyin o'chadi. O'chirish buyrug'i bor.

### N5-01 Siyosat hujjati
- `docs\maxfiylik.md` (yuqoridagi chegaralar, nima yig'iladi, kim ko'radi, qancha saqlanadi). Ota-ona uchun bir sahifalik xabar namunasi. Kod yo'q.

### N5-02 Faollik ko'rsatkichlari (mavjud ma'lumotdan)
- Hodisalardan haftalik jamlama: dars vaqtida vazifadan tashqari saytlar, bosh yo'qolishi soni, ulanish uzilishi. Faqat o'qituvchi ko'radi (/diqqat).
- Fayllar: `sia\behavior.py` (yangi, faqat events jadvalidan hisoblaydi).
- Tekshiruv: sinov ma'lumot bilan hisobot chiqadi; baza ichida rasm ustuni yo'q.

### N5-03 O'qituvchi bahosi
- Har belgi yonida [To'g'ri] [Xato signal]. "Xato" bosilsa shu tur signal kam eslatiladi (chegara oshadi). Maqsad: yolg'on signalni kamaytirish.

### N5-04 Yangi signallar faqat sinovdan keyin
- Yangi usul (masalan, boshning yo'nalishi) avval 2 hafta faqat yozib boriladi, o'qituvchi belgilari bilan solishtiriladi. Yolg'on signal ulushi yuqori bo'lsa yoqilmaydi. Alohida rozilik.

### N5-05 Har chorak ko'rib chiqish
- Muhammad direktor va ota-onalar bilan: nimalar yig'ildi, nimalar o'chdi, shikoyat bormi.

---

## Xavflar

Kodni o'qiganda topilganlar (qiymatlarni yozmayman):

| # | Xavf | Qayerda | Nima qilamiz |
|---|------|---------|--------------|
| 1 | Qulf kompyuterda qolishi mumkin: Node yiqilsa Veyon ScreenLock o'zi ochilmaydi | server.js, Veyon | N0-02, N3-05 |
| 2 | Admin PIN koddan o'qiladi, oddiy so'z, server ishga tushganda jurnalga yoziladi, server 0.0.0.0 da (sinfdagi o'quvchilar ham ko'radi) | server.js | N2-03 |
| 3 | Har ochilishda o'yin qayta ishga tushadi, killEdge yoqilgan: Edge ni taskkill /F bilan o'ldiradi. Bu "jarayonni o'ldirma" qoidasiga zid | server.js launchGame, unlockStudent | Muhammad qaror qiladi: killEdge ni o'chirish yoki faqat "ha" bilan |
| 4 | Kamera surati diskka yoziladi (snaps papkada jpg lar bor). "yuz rasmi saqlanmaydi" ga zid | server.js camsnap | N2-04 |
| 5 | Node kodida va xabarlarda "turdi" sabab kodi bor. S.I.A foydalanuvchiga "bosh kameradan yo'qoldi" deb ko'rsatsin | server.js, notify.js | N0-03 (matn o'girish) |
| 6 | Webhook manzili notify.js da qattiq yozilgan, sir fayli kod yonida oddiy matnda. Git yo'q, lekin git paydo bo'lsa tasodifan yuborilishi mumkin | notify.js, webhook-secret.txt | N2-03: .gitignore + .env |
| 7 | Telegram: egasi bo'lmasa birinchi yozgan odam owner bo'ladi. Hozir owner.txt bor, shuning uchun xavf past | telegram_bot.py | N3-06 |
| 8 | Telegram tsikli bitta oqimda: Gemini javobi kutilganda kamera so'rovi kechikadi | telegram_bot.py | N0-03 (alohida oqim) |
| 9 | S.I.A web: o'qituvchi login ga urinish cheklovi yo'q, cookie muddatsiz, HTTP, 0.0.0.0, o'quvchi tokeni URL da; data\public_url.txt trycloudflare tunnelga ishora qiladi | web.py | N3-06 |
| 10 | S.I.A da git yo'q, html-quiz da ko'p *-before-* nusxa | ikkalasi | N0-00 |
| 11 | requirements.txt da httpx yo'q (google-genai orqali o'rnatilgan). Aniq yozib qo'yish kerak | requirements.txt | N0-01 |
| 12 | O'quvchi ismlari data.json va data-2026-*.json fayllarida (bola ma'lumoti). Sinxronlash va nusxada ehtiyot bo'lish kerak | html-quiz | N4-05 |
| 13 | Kamera oynasi yopilsa/kichraysa kuzatuv to'xtaydi; faqat faol vkladka ko'rinadi; hosts.json qo'lda; hammasi bitta kompyuterda | arxitektura | N3-01, N3-02, N3-04 |
| 14 | Bola o'zi soxta so'rov yuborishi mumkin (o'quvchi API lari autentifikatsiyasiz). Shuning uchun blok faqat o'qituvchi "ha" desa | server.js | qoida 3 |
| 15 | Haddan tashqari kuzatuv: ota-ona roziligisiz kengaytirish huquqiy va ishonch muammosi | N4, N5 | rozilik shart |

## Ish tartibi (har qadam uchun)

1. Muhammad Cursor Agent ga qadamni beradi (docs\CURSOR-NAZORAT.md da tayyor so'rov).
2. Cursor avval reja ko'rsatadi, keyin kod yozadi va test ishlatadi.
3. Muhammad sinov kompyuterida tekshiradi (o'quvchi kompyuterida emas).
4. Ishlasa: git commit, keyingi qadam. Ishlamasa: oldingi commit ga qaytish.

## Maktab tizimi (butun maktab yordamchisi)

N0-N5 sinf nazoratining davomi: butun maktab uchun TZ va arxitektura `docs\maktab-tizimi-tz.md` da. Unda odamlar reyestri, dars jadvali, yuz bilan yo'qlama, begona odam ogohlantirishi, xulq signallari, direktordan o'qituvchiga uzatish, avtoyonish va maxfiylik (huquqiy) talablari bor.

Bosqichlar M0-M5 va N-qadamlar bilan moslik (qisqa):
- M1 (reyestr, jadval, Telegram uzatish, avtoyonish): N0, N3-04..N3-06, N4-01..N4-03, N1-05.
- M2 (yuz bilan yo'qlama): N1-02, N1-04, N4-04.
- M3 (begona odam): N4-03, N0-05.
- M4 (xulq signali): N5-01..N5-05.
- M5 (butun maktab): N4-04..N4-06, N3-02.

Aniqlik: N5 dagi "yuz tanish yo'q" va "video saqlanmaydi" qoidalari maktab hujjatida aniqlashtirilgan (faqat roziligi bor odamlar uchun yuz tanish, doimiy video faqat NVR da, S.I.A faqat signal lavhasini saqlaydi, avtomatik jazo yo'q). Tafsilot: maktab-tizimi-tz.md, 0-bo'lim.

## Sinf boshqaruvi qoidalari (17.12.2026)

Grok Bot 17.12.2026 dagi darsdan keyin `sinf-boshqaruvi-qoidalari.md` (S.I.A papkasi ildizida) faylini yozdi. Sinf boshqaruvi qoidalari bo'yicha farq bo'lsa, shu fayldagi eng oxirgi qoida ustun (masalan: oddiy darsda taqiqlangan faqat YouTube; kamera matni "kamerada bosh ko'rinmay qoldi").

Shu darsda sinalgan imkoniyatlar (Boshqaruv paneli, O'yin yasash rejimi, Faqat ruxsat etilgan sayt, Yangi guruh, baholar va CSV, Dars tugadi, elektr uzilgandan keyin tiklanish) `docs\maktab-tizimi-tz.md` 16-bo'limida yozilgan. N-qadamlar uchun qo'shimchalar: M1-09 ... M1-15 (16.12).

N0-N5 ga ta'siri:
- N0-03 (kamera so'rovi): xabar matni "kamerada bosh ko'rinmay qoldi", xabarda ism va o'rin (N-o'rin), IP emas. O'qituvchi joyida bo'lmasa so'rovlar to'xtaydi.
- N0-05 (hodisalar): sayt bloklari o'rniga YouTube bloki asosiy; Roblox faqat "O'yin yasash rejimi" da bloklanadi.
- N3-05 (qulf qo'riqchisi): qo'lda qo'yilgan qulf ("Hammasini blokla") ham qayta yoqilganda ochilishi kerak (16.10).
- Kodda topilgan muammo: `/api/admin/config` xato beradi (`k is not defined`), panel tugmalari sozlamani o'zgartira olmaydi (16.11). Tuzatish faqat Muhammad tasdig'i bilan.
