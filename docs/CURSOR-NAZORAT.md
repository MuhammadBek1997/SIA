# Cursor uchun qo'llanma: S.I.A nazorat (N0-N5)

Bu qisqa qo'llanma Cursor Agent rejimida nazorat yo'l xaritasini qadam-baqadam bajarish uchun.
To'liq reja: `docs\nazorat-roadmap.md`. Umumiy reja: `plan.txt`, `kuzatish-reja.md`.

## 1. Qoidalar (Cursor ga har safar eslatiladi)

- Bir vaqtda bitta qadam. Qadam tugamaguncha keyingisiga o'tmaymiz. Har qadam ishlaydigan dastur bo'lishi kerak.
- Avval reja ko'rsat, men "ha" desam kod yoz.
- Faqat qadamda aytilgan fayllarga tegasan. Boshqa fayllarni o'zgartirma.
- Kompyuter hech qachon qulfda qolmasin. Har blokdan keyin ochilganini tekshir.
- O'quvchi kompyuterida jarayon o'ldirma (taskkill yo'q), men so'ramasam.
- Kamera orqali bloklash faqat o'qituvchi (men) "ha" desa. Tugmani faqat owner bosa oladi.
- Kamerada bosh ko'rinmasa matn: "bosh kameradan yo'qoldi". "Turdi" deb yozma.
- Video va yuz rasmi saqlanmaydi, kodda ham, bazada ham.
- .env, webhook-secret.txt, data\*.session, data\login_hash.txt ni ochma, chatga chiqarma, gitga qo'shma. Parol va PIN faqat .env dan.
- Matnlar o'zbekcha (lotin), sodda va qisqa.
- Node papkasiga (C:\Users\Muhammad\html-quiz) faqat qadam shuni aytsa tegasan, oldin nusxa ol.
- Qadam oxirida: testni ishlat, nima o'zgarganini qisqa yoz, nimani qo'lda tekshirish kerakligini ayt.

## 2. N0-01 ni boshlashdan oldin (N0-00, 10 daqiqa)

1. Cursor da `D:\www\Projects\S.I.A` papkasini oching.
2. Terminalda (bir marta):
   ```
   git init
   git add .
   git status
   ```
   Ro'yxatda `.env`, `data\*.session`, `.venv` yo'qligini tekshiring. Bo'lsa to'xtang, commit qilmang. Hammasi toza bo'lsa:
   ```
   git commit -m "S.I.A: nazoratdan oldingi holat"
   ```
3. html-quiz dan nusxa: `server.js`, `notify.js`, `admin.html`, `game.html`, `hosts.json`, `data.json` fayllarini `C:\Users\Muhammad\html-quiz\arxiv\2026-12-15` papkaga ko'chirib qo'ying (nusxa, asl joyida qoladi).
4. Eski testlar o'tishini tekshiring:
   ```
   .venv\Scripts\python -m unittest discover tests
   ```
5. Telegram botni bitta nusxada ishlating. Ikkinchi nusxa ochilsa Telegram xato beradi (getUpdates to'qnashuvi).

## 3. Cursor ga beriladigan tayyor so'rov: N0-01

Cursor da yangi Agent chat oching. Quyidagini joylang:

```
Bu loyiha S.I.A (Python 3.11, papka D:\www\Projects\S.I.A). Avval shu fayllarni o'qi: docs\nazorat-roadmap.md, docs\CURSOR-NAZORAT.md, plan.txt, sia\telegram_bot.py, sia\store.py, tests\test_class_app.py.

Vazifa: N0-01. S.I.A mavjud Node nazorat serveri (http://127.0.0.1:3010) holatini o'qisin va Telegramda /sinf buyrug'i bilan ko'rsatsin.

Nima kerak:
1. Yangi fayl sia\nazorat.py: NazoratClient klassi. httpx ishlatsin. .env dan NAZORAT_URL (standart http://127.0.0.1:3010) va NAZORAT_PIN ni o'qisin. PIN bo'lsa x-pin sarlavhasi bilan yuborsin. Metodlar: health() -> GET /health, data() -> GET /api/admin/data. Vaqt chegarasi 5 soniya. Xatoda dastur yiqilmasin, o'zbekcha xato matni qaytsin.
2. data() javobidan qisqa xulosa chiqaradigan funksiya: nechta kompyuter ulangan (rows ichida online true), jami nechta, nechtasi bloklangan (locked true), kamera kuzatuvi yoqilganmi (config.camWatch). Ism yo'q kompyuterlar sonini ham ko'rsat.
3. sia\telegram_bot.py ga /sinf buyrug'i. Faqat owner uchun. Javob misoli: "17/24 ulangan. Bloklangan: 0. Ism kiritmagan: 3. Kamera kuzatuvi: yoqilgan." Node o'chiq bo'lsa: "Nazorat serveri javob bermayapti."
4. .env.example ga NAZORAT_URL va NAZORAT_PIN qatorlarini qo'sh (qiymatsiz). Haqiqiy .env ga tegma.
5. requirements.txt ga httpx ni qo'sh.
6. tests\test_nazorat.py: test_class_app.py kabi soxta HTTP server bilan: (a) to'g'ri javob -> to'g'ri xulosa, (b) server yo'q -> xato matni, yiqilish yo'q, (c) PIN sarlavhasi yuboriladi.

Qoidalar: faqat shu fayllarga tegasan. Node papkasiga tegma. Hech qanday kompyuterni bloklama yoki ochma (faqat o'qish). .env, webhook-secret.txt, data\*.session ni ochma. Avval qisqa reja ko'rsat, men "ha" desam yoz. Oxirida testlarni ishlat va natijani yoz.
```

## 4. N0-01 ni qanday tekshiramiz

Avtomatik:
```
.venv\Scripts\python -m unittest discover tests
```
Hamma test o'tishi kerak (eskilari ham, yangisi ham).

Qo'lda (faqat o'qish, hech narsa bloklanmaydi):
1. Node serverni yoqing (start.bat, port 3010).
2. S.I.A botni yoqing: `.venv\Scripts\python -m sia.telegram_bot`.
3. Telegramda botga `/sinf` yozing. Natija: "17/24 ulangan..." kabi qator.
4. Node ni to'xtating, yana `/sinf` yozing. Natija: "Nazorat serveri javob bermayapti" va bot ishlashda davom etadi.
5. Boshqa Telegram akkauntdan `/sinf` yozing: ma'lumot chiqmasligi kerak.

Hammasi to'g'ri bo'lsa: `git add . && git commit -m "N0-01: /sinf"` va keyingi qadamga.

## 5. Keyingi qadamlar uchun so'rov andozasi

Har safar shu shaklda yozing (N0-02, N0-03 va hokazo uchun):

```
Loyiha S.I.A. Avval docs\nazorat-roadmap.md dagi <QADAM ID> ni va docs\CURSOR-NAZORAT.md dagi qoidalarni o'qi.
Faqat shu qadamni bajar: <qadam nomi>. Faqat qadamda ko'rsatilgan fayllarga tegasan.
Avval reja ko'rsat. Keyin kod, test (tests\ ichida), oxirida testni ishlat.
Qoidalar: kompyuter qulfda qolmasin; jarayon o'ldirma; kamera bloki faqat owner "ha" desa; "bosh kameradan yo'qoldi" deb yoz; video va rasm saqlama; .env va sirlarga tegma.
```

Maslahat tartibi: N0-02 (blok/och) -> N0-03 (ha/yo'q tugmalar) -> N0-04 (Node ga kichik o'zgarish) -> N0-05 -> N0-06. N0-03 da diqqat: Telegram tsikli bitta oqimda, so'rov tekshiruvi alohida oqimda bo'lsin; tugma bosishni (callback_query) faqat owner dan qabul qiling.

## 6. Xavfsiz sinov qoidalari

- Bloklash va ochishni faqat sinov kompyuterida sinang (o'quvchida emas). Sinov uchun alohida IP ni yozib qo'ying.
- Bloklash sinovidan keyin `/och hammasi` (N0-02 dan keyin) yoki Veyon da qo'lda ochishni tekshiring.
- Node serverni dars paytida qayta yoqmang.
- Node ga o'zgarish kiritganda (N0-04 va keyingilar): oldin arxiv nusxasi, keyin o'zgarish, keyin eski sahifalar (/admin, o'yin) ishlashini tekshirish. Darsdan oldin emas, darsdan keyin sinang.

## 7. Nimadan ehtiyot bo'lish

- Cursor "yo'lda" boshqa narsani ham yaxshilab qo'yishi mumkin. Faqat so'ralgan fayllar o'zgarganini `git diff --stat` bilan tekshiring.
- Cursor chatga kalit yoki PIN yozsa, uni commit qilmang va .env ga ko'chiring.
- Node dagi admin PIN koddan olinadi (N2-03 da tuzatiladi). Hozircha uni chatga yozmang.
- killEdge (Edge ni majburan yopish) va suratlar (snaps) bilan nima qilish: Muhammad qarori. Cursor ga bu haqda qaror o'zi qabul qildirmang.
- Xato chiqsa: xato matnini Cursor ga bering, "faqat shu xatoni tuzat, boshqasiga tegma" deng. 3 urinishda chiqmasa `git restore .` bilan qaytib, S.I.A chatga yozing.
