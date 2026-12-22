# S.I.A — ish rejasi

Sana: 18.12.2026. Asos: `docs\SIA-umumiy-tz.md`. Kod qanday quriladi: `docs\SIA-kodlash-rejasi.md` (K0–K7).

## 0. Faraz va shartlar

Reja quyidagi faraz bilan tuzilgan:
- Hujjatlar tayyor: direktor buyrug'i, ota-ona va xodimlarning yozma roziligi, maxfiylik siyosati (M0-01 bajarilgan).
- Model masalasi hal qilingan: Gemini limiti sinf va maktab uchun yetadi.

Bu farazlar quyidagilarni **hal qilmaydi**. Ular rejada alohida qadam bo'lib turibdi:
- **Uskunalar**: server (GPU bilan), UPS, kameralar, NVR. Ularni sotib olish va o'rnatish vaqt oladi. Shuning uchun buyurtma 1-bosqichdayoq beriladi (P-qatori).
- **Node serverining kodi** (`html-quiz`) bu repozitoriyda yo'q. Sinf nazoratidagi ishlar uchun avval unga kirish kerak.
- **Bir kishi ishlashi**. Muddatlar bitta dasturchi o'z vaqtining yarmini shu loyihaga ajratishi hisobidan berilgan. Ular aniq va'da emas, mo'ljal.

## 1. Umumiy ko'rinish

| Bosqich | Nima | Mo'ljal | Natija |
|---|---|---|---|
| **0** | Sinov darsi | 1 hafta | Bitta haqiqiy dars o'tadi va rahbarga hisobot beriladi |
| **1** | Sinf nazorati barqaror | 3 hafta | Panel xatosiz ishlaydi, kompyuter qulfda qolmaydi, dars hisoboti chiqadi |
| **2** | Doim yoqiq server | 2 hafta | Elektr o'chib qaytganda tizim o'zi tiklanadi. Dars sayti HTTPS orqali ishlaydi |
| **3** | Maktab asosi | 4 hafta | Reyestr, rollar, jadval, "bolani direktorga yubor" |
| **4** | Yuz bilan yo'qlama | 5 hafta | 1 ta sinfda pilot, keyin aniqlik hisoboti |
| **5** | Begona odam | 3 hafta | Kirishda ogohlantirish, mehmonlar ro'yxati |
| **6** | Xulq signali | 5 hafta | Avval faqat yozish rejimi, keyin direktorga ogohlantirish |
| **7** | Butun maktab | 4 hafta | PostgreSQL, hamma xona va kamera ulanadi, saqlash muddatlari ishlaydi |

Hammasi bo'lib taxminan **7 oy**. Asosiy bosqichlar bilan parallel ravishda uchta qator yuradi:
- **P** — uskunalar.
- **D** — dars saytini aqlliroq qilish.
- **K** — kod yordamchisi (eng past ustuvorlik).

```
Oy:        1        2        3        4        5        6        7
Asosiy:  [0][-1-][-2-][----3----][-----4-----][--5--][-----6-----][--7--]
P:          [buyurtma, inventarizatsiya, o'rnatish]
D:            [S5 RAG]              [ma'lumot yig'iladi ........][S7]
K:                    (bo'sh vaqtda)
```

---

## 2. Bosqich 0 — Sinov darsi (1 hafta)

Maqsad: dars saytida bitta haqiqiy dars o'tadi. Rahbar natijani ko'radi va server berish haqida qaror qiladi.

| ID | Ish | Tayyor belgisi |
|---|---|---|
| 0-1 | Hisoblarni ommaviy ochish: ismlar ro'yxatidan 24 ta hisob, chop etish uchun parollar jadvali | Ro'yxat joylanadi va 24 ta hisob bir bosishda ochiladi. Jadval A4 varaqqa sig'adi |
| 0-2 | O'qituvchi jadvalida "oxirgi faollik" ustuni va "5 daqiqadan beri jim" belgisi | Jim turgan bola sariq rangda ko'rinadi |
| 0-3 | Qiynalish belgisi: bir xil xato 2 marta qaytsa yoki uzoq jim tursa | `stuck()` uchun testlar o'tadi |
| 0-4 | O'qituvchi loginiga urinishlar cheklovi: 5 marta xato bo'lsa, 5 daqiqa kutish | Test o'tadi |
| 0-5 | Dars oxiri hisoboti: nechta bola kirdi, nechtasi yordam oldi, kim qiynaldi, eng ko'p qaysi xato chiqdi. CSV ham chiqadi | `/teacher/hisobot` sahifasi ochiladi |
| 0-10 ✅ | Bolaning kodi avtomatik saqlanadi: o'zgargach bir necha soniyada va sahifa yopilayotganda. Asl dars fayli o'zgarmaydi, kod faqat bazadagi bolaning qatoriga yoziladi | Sahifa yangilansa yoki yopilib ochilsa, kod yo'qolmaydi. O'qituvchi bolaning oxirgi kodini ko'radi |
| 0-11 ✅ | "Tekshirish" tugmasi: Python kodi bola kompyuteridagi brauzerda (Pyodide) ishga tushadi, natija yoki xato ko'rinadi. HTML fayl sahifa sifatida ko'rsatiladi. Xato o'zi "Xato matni" maydoniga tushadi, natija bazaga yoziladi. O'qituvchi jadvalida "Tekshiruv" ustuni: "ishladi" yoki "xato: ..." | Bola `print` natijasini va xatoni darhol ko'radi. Cheksiz sikl sahifani qotirmaydi, 10 soniyada to'xtatiladi |
| 0-13 | Darsni yashirish (arxivlash): eski yoki noto'g'ri ochilgan dars o'qituvchi sahifasida "Yashirish" tugmasi bilan ro'yxatdan olinadi va bolalarga ko'rinmaydi. Bolalarning shu darsdagi kodi bazada qoladi | Yashirilgan dars vazifa berish ro'yxatida ham, bola sahifasida ham chiqmaydi |
| 0-12 | Muharrir (Monaco) va Pyodide fayllari S.I.A serverining o'zidan beriladi, internetga bog'liq bo'lmaydi | Internet uzilgan holda ham muharrir ochiladi va Tekshirish ishlaydi |
| 0-6 | Dars materiali: 5-sinf uchun HTML vazifa va bolalar boshlaydigan fayl | Fayl `files.py` himoyasidan o'tadi |
| 0-7 | Quruq mashq: firewall, 3 ta kompyuter va telefondan kirish. Sozlamalar tekshiriladi: `.env` dagi `NAZORAT_URL`, `NAZORAT_PIN`, `NAZORAT_HOSTS` (yoki `data\hosts.json` Node'dagi ro'yxat bilan bir xil) | O'qituvchi o'zi o'quvchi bo'lib butun yo'lni bosib chiqadi |
| 0-8 | **Dars** | — |
| 0-9 | Natijani yozish: hisobot rahbarga yuboriladi, bolalarning gaplari va topilgan muammolar yozib olinadi | `docs\sinov-darsi-natija.md` |

✅ — bajarilgan, `dars-sayti/saqlash-va-tekshirish` branch'ida (hali `main` ga qo'shilmagan). Avtomatik tekshiruv va "Topshirdim" (D-4), `input()` (D-5) sinov darsidan keyin qilinadi.

**Bosqich yakuni**: dars o'tdi, birorta kompyuter yoki bola "tiqilib qolmadi", hisobot rahbarga yetdi.

---

## 3. Bosqich 1 — Sinf nazorati barqaror (3 hafta)

Maqsad: Node bilan S.I.A har darsda ishonchli ishlaydi. 17.12 da topilgan kamchiliklar yopiladi.

**Old shart**: Node kodi (`html-quiz`) alohida git repozitoriyga olinadi va shu yerdan ishlanadi (1-1).

| ID | Ish | Manba | Tayyor belgisi |
|---|---|---|---|
| 1-1 | `html-quiz` ni gitga olish, `*-before-*` nusxalarni `arxiv\` ga ko'chirish | N0-00, N2-03 | Birinchi commit bor, sirlar gitda yo'q |
| 1-2 | Node API shartnomasi: hujjat va S.I.A tomonida shartnoma testi | N2-01 | Node'da maydon nomi o'zgarsa, test yiqiladi |
| 1-3 | `/api/admin/config` dagi xato (`k is not defined`) | M1-10 | Panelning har bir tugmasi sozlamani o'zgartiradi |
| 1-4 | PIN va o'qituvchi IP'larini `.env` ga ko'chirish, PIN jurnalga yozilmasin | N2-03 | Eski PIN rad etiladi, jurnalda PIN yo'q |
| 1-5 | "Dars tugadi" hamma rejimni o'chirsin, keyin "24 tadan N tasi ochiq" deb tekshirsin | M1-13 | "Ruxsat etilgan sayt" rejimi yoqilgan holda sinaladi |
| 1-6 | Server qayta yonganda: qo'lda qo'yilgan qulf ham ochilsin, rejimlar o'chsin, keyin "Davom ettiraymi?" deb so'ralsin | M1-11, 16.10 | Node qayta yoqib sinaladi |
| 1-7 | Qulf qo'riqchisi: Node 60 soniya javob bermasa, S.I.A qulfni o'zi `veyon-cli` orqali ochadi | N3-05 | Node to'xtatilganda qulf 2 daqiqa ichida ochiladi |
| 1-8 | Xabarlarda IP o'rniga ism va o'rin; eski webhook yo'lini o'chirish | M1-12, N0-06 | Sinov blokida xabar "Ism (N-o'rin)" ko'rinishida keladi |
| 1-9 | `/sinf` va dars terminali rejimlar va o'rinlar holatini ko'rsatadi | M1-09 | Terminaldagi holat panel bilan bir xil |
| 1-10 | Dars sessiyalari: `sessions`, `session_students`, `checks`. Terminalda "boshla" va "tugat", dars oxirida hisobot | N1-01…N1-04 | Dars oxirida 10–15 qatorlik hisobot chiqadi va bazaga yoziladi |
| 1-11 | "Yangi guruh" oqimi | M1-14, 16.7 | Avval zaxira olinadi, ismlar tozalanadi, ism kiritilguncha blok yo'q |
| 1-12 | Panelda "ruxsat etilgan sayt" uchun tugma va kalit so'zlar ro'yxati | M1-15 | Terminus'dan chiqqan bola 1 daqiqa bloklanadi, muhlatlar ishlaydi |
| 1-13 | `killEdge` va kamera suratlari (snaps) bo'yicha qarorni bajarish | N2-04 | Qaror hujjatga yozilgan |
| 1-14 | Hujjatlardagi ziddiyatlarni tuzatish (TZ 8-bo'lim) | — | Eski kamera matni hech qaysi hujjatda qolmagan |

**Bosqich yakuni**: ketma-ket 3 ta dars hech qanday qo'lda tuzatishsiz o'tadi. Qulfda qolgan kompyuter — 0 ta.

---

## 4. Bosqich 2 — Doim yoqiq server (2 hafta)

Maqsad: tizim o'qituvchi noutbukiga bog'liq bo'lmay qoladi. Elektr o'chib qaytsa, odam aralashmasdan o'zi tiklanadi.

Old shart: P-1 bajarilgan (server va UPS keltirilgan). Server bo'lmasa, vaqtincha alohida doim yoqiq kompyuter ishlatiladi.

| ID | Ish | Manba | Tayyor belgisi |
|---|---|---|---|
| 2-1 | Node, bot, dars sayti va dars terminali xizmat sifatida ishlaydi: NSSM yoki systemd, yiqilsa qayta yonadi | M1-01, N3-04 | Server qayta yoqilgach 3 daqiqada hammasi ishlaydi |
| 2-2 | BIOS'da elektr qaytganda avtoyonish; UPS ulanadi, batareya tugashidan oldin server toza o'chadi | 8-bo'lim | Elektr o'chirib sinaladi |
| 2-3 | Yuklanishda qulflarni ochish va "tizim yoqildi" xabari | M1-02 | Sinov kompyuteri bloklangan holda server qayta yoqiladi: kompyuter ochilgan bo'ladi |
| 2-4 | `sia\health.py`: Node, disk, Telegram tekshiruvi, `/tizim` buyrug'i, kunlik "ishlayapti" xabari | M1-08 | Kunlik xabar keladi |
| 2-5 | Zaxira nusxa: har kecha `classroom.db`, `data.json`, sozlamalar boshqa diskka, haftada bir tashqi diskka | S6 | Zaxiradan tiklash sinab ko'rilgan |
| 2-6 | Dars sayti HTTPS orqali ishlaydi; cookie muddatli va `Secure`; o'quvchi tokeni muddatli | S6, N3-06 | Brauzerda qulf belgisi ko'rinadi, eski cookie ishlamaydi |
| 2-7 | Serverga doimiy IP (DHCP band qilish); `studentUrl` va winwatch URL shu IP'ga o'tkaziladi | N3-04 | O'qituvchi noutbuki o'chiq bo'lsa ham dars o'tadi |

**Bosqich yakuni**: elektr o'chirib-yoqish sinovi va zaxiradan tiklash sinovi o'tadi.

---

## 5. Bosqich 3 — Maktab asosi (4 hafta)

Maqsad: S.I.A maktabdagi odamlarni, rollarni va dars jadvalini biladi. Birinchi foydali funksiya — "bolani direktorga yubor".

**Avval texnik qarz** (3-0): `telegram_bot.py` dagi uzun `main()` funksiyasi qismlarga bo'linadi (har buyruqqa alohida ishlovchi), `chat.py` va `brain.py` birlashtiriladi. Rollar qo'shilganda shu tsikl ikki baravar kattalashadi, shuning uchun bu avval qilinadi.

| ID | Ish | Manba | Tayyor belgisi |
|---|---|---|---|
| 3-0 | Bot tsiklini qismlarga bo'lish, `chat.py`/`brain.py` ni birlashtirish | — | Eski testlar va yangi buyruq testlari o'tadi |
| 3-1 | Odamlar reyestri va Excel/CSV'dan import | M1-03 | Butun maktab ro'yxati yuklanadi, qidiruv ishlaydi |
| 3-2 | Rollar, `/ulash KOD`, audit jurnali | M1-04, N4-02 | Ro'yxatda yo'q odam buyruq bera olmaydi, har buyruq jurnalga yoziladi |
| 3-3 | Jadval, xonalar, smenalar, almashtirishlar, kalendar; `who_has_class` | M1-05 | `data\timetable.json` import qilinadi, testlar o'tadi |
| 3-4 | "Bolani direktorga yubor": `/yubor`, tugmalar, 2 va 4 daqiqada eslatma | M1-06 | Pilot: direktor 5 marta chaqiradi va xabar 5 marta ham to'g'ri o'qituvchiga boradi |
| 3-5 | Sinf kompyuterlari xonalarga bog'lanadi, hodisa faqat shu xona o'qituvchisiga boradi | M1-07, N4-01, N4-03 | A xonaning hodisasi B xona o'qituvchisiga bormaydi |
| 3-6 | Veb-sahifada shaxsiy kirish: umumiy o'qituvchi paroli o'rniga har o'qituvchiga alohida | N4-02 | Har o'qituvchining o'z hisobi bor |

**Bosqich yakuni**: bir haftalik pilot. 1–2 sinfda chaqiruvlar to'g'ri yetib boradi.

---

## 6. Bosqich 4 — Yuz bilan yo'qlama (5 hafta)

Maqsad: 1 ta sinfda avtomatik yo'qlama. Yakuniy yo'qlamani o'qituvchi tasdiqlaydi.

Old shart: P-2 va P-3 bajarilgan (kameralar va GPU'li server). Tayyor vosita tanlangan (P-4).

| ID | Ish | Manba | Tayyor belgisi |
|---|---|---|---|
| 4-1 | RTSP oqimini olish, `cameras` jadvali, oqim uzilsa qayta ulanish | M2-01 | Kamera 24 soat uzluksiz ishlaydi |
| 4-2 | Yuzni ro'yxatga olish: avval rozilik tekshiriladi, 3–5 ta rasm olinadi, shablon shifrlab saqlanadi | M2-02 | Roziligi yo'q odamni kiritib bo'lmaydi (test) |
| 4-3 | Yuzni tanish: nomzodlar faqat shu sinfdan olinadi (jadval bo'yicha) | M2-03 | Natija "keldi / noaniq / yo'q" bo'ladi |
| 4-4 | Telegram'da o'qituvchiga yo'qlama ro'yxati va tuzatish tugmalari | M2-04 | Avtomatik natija va yakuniy natija alohida saqlanadi |
| 4-5 | Qo'lda yo'qlama rejimi: kamera ishlamasa yoki bola rozilik bermagan bo'lsa | M2-06 | Kamera o'chirilganda ham yo'qlama ishlaydi |
| 4-6 | Rozilik qaytarib olinsa yoki odam maktabdan ketsa, shablon o'chiriladi (`privacy.py`) | M2-07 | O'chirilgani test bilan tekshiriladi |
| 4-7 | **2 haftalik o'lchov**: avtomatik natija o'qituvchining tuzatishlari bilan solishtiriladi | M2-05 | Aniqlik hisoboti tayyor. Natijaga qarab kengaytirish yoki to'xtatish qarori qabul qilinadi |

**Bosqich yakuni**: aniqlik bo'yicha raqamli maqsad pilotdan oldin kelishiladi. O'lchov natijasi shu maqsadga yetsa, kengaytiriladi.

---

## 7. Bosqich 5 — Begona odam (3 hafta)

| ID | Ish | Manba | Tayyor belgisi |
|---|---|---|---|
| 5-1 | Kirish kamerasida odamni aniqlash | M3-01 | Kirgan odamlar sanaladi |
| 5-2 | Mehmonlar ro'yxati (`/mehmon`), muddati tugagach o'zi o'chadi | M3-02 | Muddati o'tgan yozuv qolmaydi |
| 5-3 | Noma'lum yuz chiqsa, qorovulga 3 ta tugmali xabar boradi | M3-03 | Xodim "begona" deb belgilanmaydi |
| 5-4 | Ogohlantirish bosqichlari: qorovul → zavuch → direktor; tungi rejim | M3-04, M3-05 | Sinov hodisasi bosqichma-bosqich o'tadi |
| 5-5 | 2 haftalik o'lchov: yolg'on signallar ulushi | M3-06 | Chegara sozlangan |

---

## 8. Bosqich 6 — Xulq signali (5 hafta)

| ID | Ish | Manba | Tayyor belgisi |
|---|---|---|---|
| 6-1 | Kuzatiladigan joylar xaritasi (hojatxona, kiyim almashtirish va tibbiyot xonasi kuzatilmaydi) | M4-01 | Xarita hujjatda |
| 6-2 | **Faqat yozish rejimi, 2 hafta**: signal yoziladi, hech kimga yuborilmaydi, odam belgilab chiqadi | M4-02 | Yolg'on signallar ulushi hisoblangan |
| 6-3 | Lavha faqat signal paytida saqlanadi (10–20 soniya), 30 kundan keyin o'zi o'chadi | M4-03 | Boshqa paytda video yozilmaydi |
| 6-4 | Direktorga ogohlantirish: matn, ichki havola va 3 ta tugma; signallar soni cheklangan | M4-04 | "Yolg'on signal" bosilsa, chegara oshadi |
| 6-5 | Tanaffus va dars rejimlari, kunlik jamlama | M4-05 | Tanaffusda yugurish signal bermaydi |

**Shart**: 6-2 dagi o'lchov yaxshi natija bermasa, 6-4 yoqilmaydi.

---

## 9. Bosqich 7 — Butun maktab (4 hafta)

| ID | Ish | Manba |
|---|---|---|
| 7-1 | PostgreSQL'ga o'tish (zaxira nusxadan, testlar bilan, orqaga qaytish yo'li saqlanadi) | M5-01 |
| 7-2 | Xona va kameralarni bittalab ulash, har biri 1 hafta kuzatish rejimida ishlaydi | M5-02, N4-06 |
| 7-3 | Direktorga haftalik hisobot (ismsiz) | M5-03, N4-04 |
| 7-4 | Saqlash muddatlari avtomatik ishlaydi, audit tekshiruvi | M5-04, N4-05 |
| 7-5 | Zaxiradan tiklash mashqi boshqa kompyuterda | M5-05 |
| 7-6 | Har chorakda direktor va ota-onalar vakili bilan ko'rib chiqish | M4-06, N5-05 |

---

## 10. Parallel qatorlar

### P — Uskunalar (1-bosqichdan boshlanadi)
| ID | Ish | Qachongacha |
|---|---|---|
| P-1 | Server va UPS buyurtmasi (TZ, `maktab-tizimi-tz.md` 9-bo'lim) | 2-bosqichdan oldin |
| P-2 | Tarmoq inventarizatsiyasi: MAC va hostname bo'yicha (IP o'zgarib turadi); `.111` dagi RDP masalasi | 3-bosqichdan oldin (M0-02) |
| P-3 | Kamera va NVR auditi; yetmagan kameralarni olish; alohida VLAN | 4-bosqichdan oldin (M0-03) |
| P-4 | Tayyor vositalarni sinash: Frigate, CompreFace yoki Double Take, OpenCV YuNet/SFace. Litsenziyalarni tekshirish | 4-bosqichdan oldin (M0-04) |

### D — Dars sayti
| ID | Ish | Qachon |
|---|---|---|
| D-1 | S5 RAG: o'qituvchi belgilagan dars parchalari javobga qo'shiladi | 1-bosqichdan keyin |
| D-2 | O'qituvchi javobga baho qo'yadi (yaxshi/yomon), shu bilan ma'lumot yig'iladi | D-1 bilan birga |
| D-3 | S7 fine-tuning: ismsiz savol-javoblar yetarlicha yig'ilgach | 6-oydan keyin |
| D-4 | Avtomatik tekshiruv va "Topshirdim" tugmasi: o'qituvchi darsga kutilgan natijani yoki tekshiruvlarni yozadi, bola topshirganda ular brauzerda ishlaydi, natija o'qituvchi jadvalida va dars hisobotida ko'rinadi | Sinov darsidan keyin (0-11 ustiga quriladi) |
| D-5 | `input()` bilan ishlaydigan dasturlar: Tekshirishda bola kiritadigan qiymatlar uchun maydon | D-4 bilan birga |

### K — Kod yordamchisi (eng past ustuvorlik, bo'sh vaqtda)
`plan.txt` dagi 3–6 va 8-bosqichlar: vositalar → agent tsikli → `skills\` → loyihada ishlash (diff ko'rsatib, ruxsat bilan) → ovoz. Sinf va maktab ishlarini to'xtatmaydi.

---

## 11. Ish qoidalari

1. Bir vaqtda faqat bitta asosiy qadam bajariladi. Parallel qatorlarda kod emas, asosan buyurtma va sinov ishlari bo'ladi.
2. Har qadam alohida branch'da qilinadi, testlar o'tishi shart, keyin pull request ochiladi va `main` ga qo'shiladi.
3. Har bosqich oxirida qisqa natija yoziladi: nima ishladi, nima ishlamadi, keyingi bosqichda nima o'zgaradi. Shu natija rejani yangilaydi.
4. Video bilan ishlaydigan bosqichlarda (4–6) avval o'lchov qilinadi, keyin kengaytiriladi. O'lchov natijasi yomon bo'lsa, to'xtash ham to'g'ri qaror hisoblanadi.
