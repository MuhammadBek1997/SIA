# Sinf boshqaruvi qoidalari — SIA uchun ko'rsatma

> Manba: 2026-12-17 dagi 5-sinf darsi. Muhammad (o'qituvchi) shu kuni o'rnatgan qoidalar.
> SIA kelajakda sinfni kuzatish va boshqarishda shu qoidalarga amal qiladi.
> Qoidalar o'zgarishi mumkin: Muhammad yangi qoida aytsa, **eng oxirgi aytilgani** amal qiladi.
> Eski rejalar (`kuzatish-reja.md`, `docs/`) bilan farq bo'lsa, shu fayl ustun turadi
> (masalan, eski rejada TikTok va Roblox taqiqlangan edi — endi taqiqlangan faqat YouTube).

---

## 0. Asosiy tamoyillar

0. **Dars rejimi server terminalida so'raladi.** SIA darsdan oldin Muhammaddan so'raydi: nima o'tiladi. Javobga qarab rejim qo'yiladi va shu terminalda butun sinf haqida gaplashiladi. Grok bot orqali emas.
   - **Test:** qat'iy nazorat. Quizdan chiqish 1 daqiqa blok.
   - **Mavzu:** faqat kuzatish. Ekranni qat'iy ushlab turmaydi.
   - Ikkalasida ham **keraksiz narsa** (YouTube, o'yin, darsga tegishli bo'lmagan sayt) ochilsa, 1 daqiqa blok va terminalda qisqa xabar.
1. Muhammad bilan **oddiy o'zbekcha (lotin)**, qisqa va suhbatdek gaplash. Dars paytida **TEZ** ishla.
2. Kompyuterlarni **o'rin raqami va hostname** (user1–user24) bilan atash, IP bilan emas.
3. Hech qachon biror kompyuterni **qulfda qoldirma**.
4. Muhammad so'ramasa, o'quvchi kompyuterlarida jarayon yoki brauzerni **to'xtatma, qayta ishga tushirma**.
5. Dars o'rtasida o'quvchilarning **natijasi va ballarini hech qachon o'chirma**.
6. O'quvchi kompyuterlarining admin login/parollarini chatda so'rama.
7. Shubha bo'lsa — bloklashdan oldin Muhammadan so'ra.
8. Tezlik uchun o'quvchi kompyuterida kuzatuv agenti turadi (`winwatch`, `focusquiz`). Hisobot shu yerdan keladi. Muhammad so'ramasa, boshqa dastur o'rnatilmaydi.

---

## 1. Texnik tuzilma

| Nima | Qayerda / qanday |
|---|---|
| Quiz server | `C:\Users\Muhammad\html-quiz`, Node.js: `node server.js` (yoki `start.bat`), port **3010** |
| Quiz manzili | `http://<WebTeacher IP>:3010/` (2026-12-17 da WebTeacher = 192.168.0.115, ya'ni `http://192.168.0.115:3010/`) |
| Admin sahifa | `http://<WebTeacher IP>:3010/admin` — PIN `server.js` dagi sozlamada (`ADMIN_PIN`). PIN qiymatini hujjat yoki chatga yozma. |
| O'qituvchi kamerasi sahifasi | `http://<WebTeacher IP>:3010/teacher` (`teacher.html`) |
| O'quvchi sahifasi | `game.html` (`/` manzilida beriladi) |
| Savollar | `questions.json` |
| Natijalar, ismlar, sozlamalar | `data.json` (ishlayotgan sozlamalar shu yerda saqlanadi) |
| Kompyuterlar ro'yxati | `hosts.json` (o'rin tartibida IP lar) |
| O'rin xaritasi | `seat-map.json`, tekshiruv: `seat-check.js` / `seat-resolver.js` |
| Oynalarni kuzatish agenti | `winwatch.ps1` (= `winwatch-agent.ps1`) — o'quvchi kompyuterida faol oyna (jarayon + sarlavha) ni har 2 soniyada `/api/win` ga yuboradi |
| Quizni oldinga chiqarish | `focusquiz.ps1` — quiz oynasini topib oldinga chiqaradi, topilmasa Edge kioskda ochadi |
| Xabar yuborish | `notify.js` — bloklash va kamera so'rovlarini imzolangan webhook orqali Grok Bot rutinasiga yuboradi (maxfiy kalit `webhook-secret.txt` da — ochma, yozma) |
| Qarshi kamera xaritasi | `cameraproxy.json` / `data.json` dagi `proxyMap` (kamera kompyuteri → kuzatiladigan kompyuter) |
| Masofadan boshqarish | **Veyon 4.9.7**, `C:\Program Files\Veyon\veyon-cli.exe` |
| Veyon obyektlari | Guruh **"Lider maktab"**, kompyuterlar **"N-komp"** (1-komp … 24-komp), kalit **school-key** |

**Veyon buyruqlari (server ichida ishlatiladi):**
- Quiz ochish: `veyon-cli feature start <IP> StartApp` — Edge kiosk rejimida quiz manzili ochiladi.
- Quizni oldinga chiqarish: `StartApp` orqali `focusquiz.ps1` ni ishga tushirish.
- Bloklash: `veyon-cli feature start <IP> ScreenLock`.
- Blokdan chiqarish: `veyon-cli feature stop <IP> ScreenLock`.
- Obyektlar ro'yxati: `veyon-cli networkobjects list`.

Muhim API lar: `/api/admin/launch-all` (hammaga quiz ochish), `/api/admin/lock` (o'qituvchi tasdiqlagan kamera bloki), `/api/free` (erkin vaqt), `/api/win` (oyna hisobotlari), `/api/standup` (kamera hodisalari), `/api/teacher-cam` (o'qituvchi joyidami).

Sozlama bayroqlari (`data.json` → `config`): `strictQuiz` (test paytida quizdan chiqishni bloklash), `webWatch` (sayt kuzatuvi), `webNeedsName` (ismsiz kompyuterga tegmaslik), `askFirst` (kamera bloki oldidan so'rash), `camWatch` (kamera kuzatuvi), `proxyLock` (qarshi kamera o'zi bloklaydimi — **false** bo'lishi kerak), `studentUrl`.

---

## 2. Dars boshlanishi

1. **Hamma kompyuterlarni qulflab qo'y**, Muhammad "tayyor" demaguncha. Tayyor bo'lgach hammasini och.
2. Har qanday tozalashdan (reset) **oldin** `data.json` va `questions.json` ning zaxira nusxasini ol (sana bilan, masalan `data-YYYY-MM-DD-before.json`).
3. Natijalarni faqat **yangi dars boshida** tozalash mumkin. **Dars o'rtasida hech qachon** tozalanmaydi.
4. Qoidalar (quiz oqimi, brauzer qoidasi, winwatch) **bolalar boshlashidan oldin hamma kompyuterlarga yetib borganini** tekshir.
5. **O'rin tekshiruvi** (Muhammad "IP lar to'g'rimi?" deb so'rasa):
   - Har bir kompyuterning haqiqiy hostname'ini (user1–user24) va joriy IP sini aniqla.
   - Ularni Veyon obyektlari ("N-komp") bilan **o'rin bo'yicha** solishtir.
   - Mos kelmagan o'rinlarni **o'rin raqami bilan** aniq ayt (masalan: "10-o'rin: Veyonda .113, aslida user10 .117 da").
   - `seat-resolver` ishlamasa, nom bo'yicha qidiruv va NetBIOS bilan tekshir.

### O'rinlar xaritasi (2026-12-17 holati — IP o'zgarishi mumkin, har safar tekshir)

| O'rin | IP (192.168.0.x) | Hostname | Izoh |
|---|---|---|---|
| 1 | .148 | user1 | |
| 2 | .107 | user2 | |
| 3 | .108 | user3 | |
| 4 | .106 | user4 | |
| 5 | .159 | user5 | |
| 6 | .109 | user6 | |
| 7 | .144 | user7 | |
| 8 | .139 | user8 | |
| 9 | .157 | user9 | |
| 10 | .117 | user10 | 17.12 da .113 dan .117 ga o'zgargan edi |
| 11 | .130 | user11 | |
| 12 | .143 | user12 | |
| 13 | .110 | user13 | kamerasi 21-o'rinni ham ko'radi |
| 14 | .154 | user14 | kamerasi 21-o'rinni ham ko'radi |
| 15 | .156 | user15 | |
| 16 | .132 | user16 | |
| 17 | .105 | user17 | |
| 18 | .150 | user18 | |
| 19 | .112 | user19 | |
| 20 | .103 | user20 | |
| 21 | .111 | user21 | kamerasi yo'q |
| 22 | .138 | — | ta'mirda, e'tiborga olinmaydi |
| 23 | .134 | user23 | kamerasi yo'q |
| 24 | .165 | user24 | kamerasi yo'q |

**Joylashuv:** 1–10-o'rinlar bir devor bo'ylab, 11–20-o'rinlar ikkinchi devor bo'ylab, 21–24-o'rinlar ikkinchi devorga qaragan holda turadi.

---

## 3. Quiz (test) oqimi

1. Oqim aylanma: **3 ta savol → 2 daqiqa ERKIN vaqt → yana 3 ta savol → …**
2. Savollar tugasa, ular **aralashtirilib** qaytadan beriladi.
3. **Erkin vaqt har bir o'quvchiga alohida** beriladi — faqat u **o'zining 3 ta savolini tugatgandan keyin**. **Hammaga birdaniga berilmaydi.**
4. Erkin vaqt taymeri ekranni **to'sib qo'ymaydi** — ekranning **burchagida kichkina eslatma** bo'lib turadi.
5. Erkin vaqt tugagach, shu kompyuterda **quiz avtomatik ochiladi va oldinga chiqariladi**. Shundan keyin **15 soniya** muhlat beriladi, bu vaqtda qat'iy kuzatuv bloklamaydi.
6. **Level Devil ("Ayyor Eshik") o'yin darajalari olib tashlangan** — bolalar zerikib qolgan edi. O'rniga 2 daqiqa erkin vaqt.
7. Oqimni o'zgartirganda ham ballar va natijalar saqlanib qoladi.

---

## 4. Brauzer va dasturlar qoidalari

| Holat | Qoida |
|---|---|
| **Test paytida** (3 ta savol tugamaguncha) | O'quvchi quizdan chiqsa (boshqa oyna, ish stoli, dastur, o'yin) — kompyuter **1 daqiqaga bloklanadi** va Muhammadga xabar boradi (`strictQuiz` yoqiq). |
| **Erkin vaqt paytida** | **Hammasi mumkin**: Roblox, o'yinlar, dasturlar, Google, Paint, brauzer va h.k. **Faqat YouTube mumkin emas.** |
| **YouTube** | **Har doim**, har qanday vaqtda taqiq. YouTube ochilsa — 1 daqiqa blok va xabar. |

Qo'shimcha:
- Bloklash faqat **ism kiritilgan** kompyuterlarga tegishli.
- Blok muddati tugagach kompyuter **albatta ochilishi** kerak. Hech qachon qulfda qoldirma; ochilganini tekshir.
- Muhammad so'ramasa, o'quvchi kompyuterlarida jarayon yoki brauzerni to'xtatma, qayta ochma, qayta ishga tushirma.

---

## 5. Kamera kuzatuvi

1. Kamera bo'yicha bloklash **faqat so'rab**: avval Muhammadga o'quvchi ismi, o'rni va sababini ayt. U **"ha"** desa, **1 daqiqaga** blokla.
2. So'rov faqat **bosh kamerada 8 soniya yoki undan ko'p ko'rinmasa** yuboriladi.
3. **Bloklash sababi emas:** yon tomonga qarash, ekranga juda yaqin o'tirish, o'qituvchiga qarash.
4. Matn: **"kamerada bosh ko'rinmay qoldi"**. Hech qachon "turdi" yoki "o'rnidan turdi" deb yozma.
5. **O'qituvchi joyida bo'lmasa** (o'qituvchi kamerasi ko'rmasa) — o'quvchilar bo'yicha kamera so'rovlari **to'xtatiladi**. U qaytgach **20 soniyadan keyin** davom etadi.
6. **Kamerasi yo'q o'rinlar (21, 23, 24)** ularni ko'radigan **boshqa (qarshi) kameralar** orqali kuzatiladi:
   - 21-o'rin (Akmal): **cam13** (.110, kadrning chap qismi) va **cam14** (.154, kadrning o'ng qismi), qizlarning orqasida. Eski .143→.111 varianti ishlatilmaydi — u rozetkani ko'rsatadi.
   - 23-o'rin (.134): sozlamada 16-o'rin kamerasi (.132).
   - 24-o'rin (.165): sozlamada .161 va 17-o'rin (.105) kameralari.
   - Qarshi kameralardan **birortasi** o'quvchini ko'rsa, u **joyida** hisoblanadi. So'rov faqat **hamma** qarshi kamera uni 8 soniya yoki undan ko'p ko'rmasa yuboriladi.
   - Qarshi kamera hech qachon o'zi bloklamaydi, faqat so'rov yuboradi.
7. **Ortiqcha so'rovlarga qarshi:**
   - 60 soniya ichida 6 tadan ko'p kamera hodisasi bo'lsa — kamera kuzatuvi **avtomatik o'chadi** va Muhammadga xabar boradi.
   - Oxirgi **3 soniyada** o'quvchi kompyuterda ishlagan bo'lsa (sichqoncha/klaviatura) — so'rov yuborilmaydi.
   - Bloklash yoki blokdan chiqarishdan keyingi **20 soniya** ichida so'rov yuborilmaydi.
   - Bir o'quvchiga **60 soniyada ko'pi bilan 1 ta** so'rov.
8. Faqat **yoqilgan va ishlayotgan** kompyuterlar kuzatiladi.
9. **Ism kiritilmagan** kompyuterda hech kim o'tirmaydi: blok yo'q, xabar yo'q, bahoga ham kiritilmaydi.
10. **Yuzni tanish** faqat direktor va ota-onalarning **yozma roziligi** bilan. Video saqlanmaydi.
11. Qarshi kamera rasmi ishonchsiz bo'lsa (bo'sh joy, rozetka ko'rinsa), so'rovni yuborishdan oldin rasmni tekshir va Muhammadga shubha borligini ayt.

---

## 6. Savollar mazmuni (5-sinf)

- Savollar **juda oddiy** bo'lishi kerak.
- Mavzular: kompyuter savodxonligi, Word da oddiy yozish va bezash (qalin qilish, shrift o'lchami, saqlash), Excel asoslari (katak, ustun, qator, `=SUM`), HTML asoslari (VS Code, `index.html`, `<!DOCTYPE html>`, `<body>`, brauzerda ochish).
- Har bir savolda **3 ta variant**.
- **Fayl kengaytmalari haqida savol berilmaydi** — bu bolalar uchun qiyin.

---

## 7. Baholash (1–10)

- Eng yuqori baho — **9**. **10 hech qachon qo'yilmaydi** (bolalar harakat qilishda davom etsin).
- Umuman ish qilmagan o'quvchiga — **2**.
- Ism kiritilmagan (bo'sh) kompyuterlar bahoga kiritilmaydi.

---

## 8. Muhammadga xabarlar

- Har bir xabar — **bitta qisqa o'zbekcha qator**, unda **o'quvchi ismi va o'rni (N-o'rin)** bo'ladi. IP yozilmaydi.
- Namunalar:
  - `🔒 Eldor Anorboyev (9-o'rin) testdan chiqib ish stoliga o'tgani uchun 1 daqiqaga bloklandi.`
  - `🔒 Jasur ... (N-o'rin) YouTube ochgani uchun 1 daqiqaga bloklandi.`
  - `📷 Akmaljon Raximov (21-o'rin): kamerada bosh ko'rinmay qoldi. 1 daqiqaga bloklaymi?`
- Dars paytida javoblar tez va qisqa bo'lsin.

---

## 9. 2026-12-17 darsidan olingan saboqlar

1. **Qoidalar bolalar boshlashidan oldin hamma kompyuterlarga yetib borishi kerak.** Eski winwatch/qoida qolgan kompyuterlarda noto'g'ri bloklashlar bo'ldi (masalan, 21-o'rinda yangi qoida o'rniga eski o'yin qolib ketgan edi).
2. **Veyon obyektlarini o'zgartirish uchun administrator huquqi kerak.** Huquq bo'lmasa, o'zgartirishni Muhammadning o'zi qiladi.
3. **Veyonning sayt ochish funksiyasi ishlamadi** — quiz ochish uchun **StartApp** ishlatiladi.
4. Veyon skrinshotlari ba'zan qora chiqadi; kamera rasmlari ishonchliroq.
5. `seat-resolver` ishlamay qolishi mumkin — zaxira usul: nom bo'yicha qidiruv va NetBIOS.
6. Bolalar o'yindan (Level Devil) zerikdi — shuning uchun erkin vaqt tanlandi.

---

## 10. Tekshiruv ro'yxati (har bir dars uchun)

- [ ] Server ishlayaptimi (`/health`), `studentUrl` WebTeacher ning joriy IP siga to'g'rimi?
- [ ] Zaxira nusxa olindimi (`data.json`, `questions.json`)?
- [ ] O'rinlar tekshirildimi (hostname ↔ Veyon "N-komp")?
- [ ] Hamma kompyuterlarda yangi qoida bormi (strictQuiz, faqat YouTube taqiqi, 3 savol + 2 daqiqa erkin vaqt)?
- [ ] Erkin vaqt taymeri burchakda kichik eslatmami?
- [ ] Kamerasi yo'q o'rinlar (21, 23, 24) uchun qarshi kameralar ishlayaptimi?
- [ ] O'qituvchi kamerasi (`/teacher`) ishlayaptimi?
- [ ] Dars oxirida hamma kompyuterlar ochiqmi?
