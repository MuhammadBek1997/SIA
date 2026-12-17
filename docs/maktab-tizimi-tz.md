# S.I.A - Maktab tizimi: TZ va arxitektura

Sana: 15.12.2026. Holat: qoralama (Muhammad ko'rib chiqadi).
Yangilandi: 17.12.2026 - 16-bo'lim qo'shildi (Grok Bot bilan sinalgan sinf boshqaruvi).
Fayl: `docs\maktab-tizimi-tz.md`

## 0. Bu hujjat nima va oldingi hujjatlar bilan aloqasi

Bu hujjat `docs\nazorat-roadmap.md` (N0-N5) va `kuzatish-reja.md` ni kengaytiradi: sinf nazoratidan butun maktab yordamchisiga o'tadi. Ularni bekor qilmaydi. Sinf kompyuterlarini boshqarish (Node + Veyon) o'zgarmaydi, u shu tizimning bir moduli bo'lib qoladi.

Bitta joyda oldingi hujjatlarga aniqlik kiritiladi (to'qnashuv bo'lmasligi uchun):

| Oldingi qoida | Shu hujjatda qanday aniqlashadi |
|---|---|
| N5: "Yuzni tanish yo'q" | Yuz tanish faqat yo'qlama va begona aniqlash uchun, faqat yozma roziligi bor odamlar uchun. Kayfiyat/his aniqlash, yuz bo'yicha "ball" va jazo YO'Q. |
| N5 / kuzatish-reja: "Video saqlanmaydi" | S.I.A doimiy video saqlamaydi. Uzluksiz yozuv faqat NVR da, qat'iy muddat bilan. S.I.A faqat signal bo'lganda qisqa lavha (10-20 soniya) yoki rasm saqlaydi, direktor buyrug'i va rozilik asosida. |
| N5: "Kamera tahlili faqat bola brauzerida" | Bu faqat sinf kompyuteridagi kamera (/?cam=1) uchun qoladi. Maktab kameralari (NVR) serverda tahlil qilinadi. |
| N5: "Qaror o'qituvchida, avtomatik jazo yo'q" | Saqlanadi va kuchayadi: hamma signalda qaror odamda (direktor, zavuch, o'qituvchi, qorovul). |
| N5: "Gemini ga rasm yuborilmaydi" | Saqlanadi. Yuz va video hech qachon tashqi AI xizmatiga yuborilmaydi. Hammasi maktab serverida. |
| "Bosh kameradan yo'qoldi" (turdi demaymiz) | Sinf kompyuter kamerasi uchun saqlanadi. Maktab kameralarida: "tartibsizlik belgisi", "janjal belgisi" (aybdor deb yozilmaydi). |
| `sinf-boshqaruvi-qoidalari.md` (17.12.2026, Grok Bot) | Sinf boshqaruvi qoidalari bo'yicha farq bo'lsa, shu fayldagi eng oxirgi qoida ustun. Masalan: oddiy darsda taqiqlangan faqat YouTube (Roblox erkin vaqtda mumkin); kamera matni "kamerada bosh ko'rinmay qoldi". Tafsilot: 16-bo'lim. |

## 1. Maqsad

S.I.A butun maktab yordamchisi bo'ladi. Muhammad (maktab ma'muriyati tomonidagi IT o'qituvchi) hamma qurilmani o'zi sozlaydi. Tizim:

1. Elektr qaytganda o'zi yonadi va maktabni doimiy kuzatuvda ushlaydi (tizim sog'lig'i ham).
2. Maktabdagi hamma odam bazada: ma'muriyat, o'qituvchilar, o'quvchilar, xodimlar.
3. Yuz bo'yicha avtomatik yo'qlama qiladi (o'qituvchi tuzatadi).
4. Begona odam yurganda ogohlantiradi.
5. Bolalar xulqini kuzatadi: janjal yoki tartibsizlik belgisini topsa direktorga Telegramda xabar beradi.
6. Direktor "Falonchini direktorga yubor" desa, dars jadvaliga qarab hozir shu bola qaysi o'qituvchida bo'lsa, o'shanga xabar boradi.

Qoida (hamma modulga): hamma muhim qarorni odam qiladi. Avtomatik jazo yo'q. Sinf kompyuteri qulfda qolmaydi.

Rozilik: Muhammad tasdiqladi: kamera ruxsati muammo emas, ota-onalar rozi bo'ladi. Baribir yozma rozilik va buyruq kerak (10-bo'lim), ular rasmiy hujjat sifatida olinadi.

## 2. Hozirgi holat (fakt)

- Maktab tarmog'i 192.168.0.x, router .1. Jami 37 ta qurilma topilgan.
- 24 ta o'quvchi kompyuteri + o'qituvchi kompyuteri (.104): Veyon porti 11100 ochiq.
- Veyon yo'q 11 ta qurilma: .116 .117 .120 .122 .151 .166 .168 .169 .170 .171 .172. Ular nima ekani noma'lum (printer, telefon, noutbuk, kamera yoki boshqa). Inventarizatsiya kerak (M0-02).
- Shu tarmoqda RTSP (554) kamera topilmadi. Kameralar NVR da yoki boshqa tarmoqda bo'lishi mumkin.
- .111 da RDP ochiq. Bu xavf (13-bo'lim).
- Ishlaydi: Node nazorat serveri (port 3010), Veyon 4.9.7, kamera sahifasi, winwatch agent, Telegram bot (S.I.A, Python), dars sayti (port 8765), classroom.db (lessons, students, work).
- Yo'q: odamlar reyestri, dars jadvali, yo'qlama, maktab kameralari bilan ishlash, doimiy ishlovchi server, UPS.
- 17.12.2026: Grok Bot bilan sinf boshqaruvi sinaldi. Node serverga "Boshqaruv paneli" (`panel.js`, `/admin`), "O'yin yasash rejimi" va "Faqat ruxsat etilgan sayt" qo'shilgan. Qoidalar: `sinf-boshqaruvi-qoidalari.md`. To'liq tavsif va topilgan muammolar: 16-bo'lim.

## 3. Rollar

| Rol | Nimani ko'radi | Nima qila oladi |
|---|---|---|
| Direktor | Hamma hisobot, yo'qlama xulosasi, begona va xulq signallari, lavha/rasm (faqat o'ziga) | "Bolani direktorga yubor", signalni tasdiqlash/rad etish, rollarni tasdiqlash, mehmon ruxsati, maxfiylik sozlamalari |
| Zavuch (direktor o'rinbosari) | Butun maktab yo'qlamasi, jadval, signallar (direktor ruxsat bergan miqdorda) | Jadval va almashtirish (o'qituvchi o'rniga) kiritish, "bolani chaqir" (direktor nomidan emas, o'z nomidan), signal bilan ishlash |
| O'qituvchi | Faqat o'z sinfi/darsi: yo'qlama, o'z xonasidagi kompyuterlar | Yo'qlamani tuzatish, o'z xonasida kamera so'roviga "ha/yo'q", chaqiruvni qabul qilish, o'z darsiga hisobot |
| Qorovul | Kirish: mehmon ro'yxati, begona ogohlantirishi. O'quvchi ma'lumoti yo'q | Mehmon yozish (/mehmon), begonani "tanish/mehmon/begona" deb belgilash |
| IT admin (Muhammad) | Qurilmalar, tizim holati, jurnal (audit). Lavha va rasm: standart bo'yicha yo'q, faqat direktor ruxsati bilan | Reyestr importi, kamera/server/UPS sozlash, rollar berish, zaxira, yangilash |
| Boshqa xodimlar | Faqat o'zi haqida (reyestrda) | Tizim bilan ishlamaydi, faqat yo'qlama/kirish uchun bazada bor |

O'quvchilar tizim foydalanuvchisi emas (hozircha). Ular faqat reyestrda va dars sayti (web.py) orqali o'qiydi.

Jismoniy eslatma: IT admin serverga jismoniy kira oladi. Shuning uchun diskni shifrlash, audit va "kim lavhani ko'rdi" jurnali majburiy (10-bo'lim).

## 4. Modullar

### 4.1 Odamlar reyestri (people)
- Kim: o'quvchilar, o'qituvchilar, ma'muriyat, xodimlar, qorovul, doimiy mehmonlar (masalan, ota-ona vakili, ta'mirchi, ro'yxatdan o'tgan).
- Maydonlar: id, familiya-ism, tur (o'quvchi/o'qituvchi/ma'muriyat/xodim/mehmon), sinf (o'quvchi uchun), kichik guruh (masalan, informatika bo'linishi), Telegram id (rol berish uchun), faol (ha/yo'q), rozilik holati (yozma rozilik sanasi), yuz uchun rozilik (alohida belgi), izoh.
- Import: Excel/CSV dan (e-maktab yoki maktab ro'yxati qo'llanadigan bo'lsa, undan eksport), keyin qo'lda tuzatish.
- Mavjud `students` jadvali (dars sayti uchun, token va parol bilan) alohida qoladi. Reyestrdagi o'quvchi `students.id` ga ixtiyoriy bog'lanadi (ism bo'yicha tasdiq bilan).
- Telegramga ulash: bir martalik kod (/ulash KOD). Kod muddati 15 daqiqa. Rolni IT admin/direktor tasdiqlaydi.

### 4.2 Dars jadvali va xonalar (timetable)
- Jadvallar: `rooms` (xona, qavat, kompyuter xonasi belgisi), `subjects`, `bell_schedule` (qo'ng'iroq jadvali, smena bo'yicha: 1-smena/2-smena), `timetable` (hafta kuni, dars raqami, sinf yoki kichik guruh, fan, o'qituvchi, xona), `substitutions` (almashtirish: sana, dars, yangi o'qituvchi/xona), `calendar` (bayram, chorak ta'tili, qisqartirilgan kun).
- Asosiy savol funksiyasi: `who_has_class(student, moment)` -> (o'qituvchi, xona, dars). Almashtirish va kalendarni hisobga oladi. Tanaffusda: keyingi dars o'qituvchisi + sinf rahbari.
- Kiritish: Excel/CSV import, keyin zavuch Telegram/veb orqali almashtirish kiritadi.
- Mavjud N1-05 (dars jadvali) shu modulning ichiga qo'shiladi: yagona jadval.

### 4.3 Yuz bilan yo'qlama (attendance)
Oqim:
1. Dars boshlanishidan 2 daqiqa oldin va 10 daqiqa ichida jadvaldagi xona kamerasi (yoki kirish kamerasi) kadrlarini olish.
2. Yuzlarni topish va faqat shu sinfning o'quvchilari bilan solishtirish (nomzodlar soni 25-30 ta, butun maktab emas: bu aniqlikni ancha oshiradi).
3. Natija har o'quvchi uchun: "keldi" (ishonch yuqori), "noaniq" (ishonch past yoki yuz ko'rinmadi), "yo'q" (hech qachon topilmadi). "Yo'q" deb darhol yozilmaydi: avval "noaniq" ro'yxatiga tushadi.
4. O'qituvchi Telegramda qisqa ro'yxat oladi: "5-A, 2-dars: keldi 24, noaniq 2 (Ali, Vali), yo'q 1 (Sara)". Tugmalar bilan tuzatadi.
5. Yakuniy yo'qlama o'qituvchi tasdiqlaganidan keyin yoziladi (`attendance_marks`: kim tuzatdi, avtomat natija, yakuniy natija).
6. Yo'qlama jurnali zavuchga ham tushadi (kun oxiri hisobot).
- Yuz shablonlari (embedding) `face_templates` da, shifrlangan. Asl rasm faqat ro'yxatga olishda (enrolment) kerak va undan keyin ham saqlanmaydi (yoki yopiq arxivda, rozilik bo'yicha).
- Yuz ro'yxatga olish (enrolment): har bolaning 3-5 ta rasmi (maktab hujjat rasmi ham bo'ladi), turli burchak. IT admin + sinf rahbari bilan.
- Kamera yo'q yoki ishlamasa: qo'lda yo'qlama (Telegram ro'yxat), tizim to'xtab qolmaydi.
- Yo'qlama jazo vositasi emas: kechikish yoki yo'qlik uchun avtomatik hech narsa qilinmaydi.

### 4.4 Begona odam ogohlantirishi (stranger alert)
- Kameralar: kirish, vestibyul, koridorlar, hovli. Dars vaqtida va dars tugagandan keyin (tungi rejim) alohida qoidalar.
- Qoida: yuzi bazada bor (xodim, o'quvchi, doimiy mehmon) yoki mehmon ro'yxatida (guest list) bor odam begona emas. Qolgani "noma'lum odam".
- Mehmon ro'yxati: qorovul Telegramda /mehmon Ism, kim bilan uchrashadi, qachongacha yozadi. Ixtiyoriy: mehmonning rasmi (uning roziligi bilan), shunda tizim uni begona demaydi. Ro'yxat muddati o'tgach o'zi o'chadi.
- Ogohlantirish bosqichlari (har safar hammaga yuborilmaydi):
  1. Kirishda noma'lum yuz: qorovulga "Kirishda noma'lum odam. Tanish / Mehmon / Begona?" (3 tugma).
  2. Ichkarida (koridor) mehmon ruxsatisiz 3 daqiqadan ortiq: qorovul + zavuchga.
  3. "Begona" deb tasdiqlansa yoki dars tugaganidan keyin/tunda har qanday odam: qorovul + zavuch + direktor.
- Har ogohlantirishda: vaqt, kamera nomi, kichik rasm (qaysi kanalga yuborilishi 10-bo'limdagi savolga bog'liq).
- Tugmalar o'rgatadi: "Tanish" deb belgilangan yuz keyinchalik "mehmon (tanish)" ro'yxatiga qo'shiladi (qorovul/zavuch tasdig'i bilan).
- Cheklov: yuz ko'rinmasa (orqasi, shapka, niqob) faqat "odam bor" signali bo'ladi, shaxs aniqlanmaydi.

### 4.5 Xulq va janjal belgisi (behaviour)
- Qaysi joylar: koridor, hovli, oshxona, zal. Sinf ichida kamera bo'lsa faqat o'qituvchi roziligi va ota-onalarga xabar bilan. Hojatxona, kiyim almashtirish xonasi, tibbiyot xonasi, o'qituvchilar xonasida kamera YO'Q.
- Nima aniqlanadi (signal turlari): tez-tez va keskin harakat bir-biriga yaqin 2+ odam (janjal belgisi), odamlar to'planishi (to'da), yiqilib qolgan odam, yugurish (tanaffusdan tashqari), ruxsatsiz joyda odam (tungi). Faqat signal, hukm emas.
- Signal oqimi:
  1. Model signal beradi (ishonch bahosi bilan). Bir kadr emas, kamida N soniya davom etganda hisoblanadi.
  2. S.I.A 10-20 soniyalik lavha (signaldan 5 soniya oldin va 10 soniya keyin) yoki 1-3 rasm saqlaydi. Boshqa joyda saqlanmaydi.
  3. Navbatchi javobgarga (direktor yoki u tayinlagan zavuch) Telegramda xabar boradi: tur, joy, vaqt, ishonch darajasi (yuqori/o'rta), lavhaga havola.
  4. Tugmalar: [Ko'rdim, hal qilaman] [Yolg'on signal] [Yordam kerak]. Javob jurnalga yoziladi.
  5. "Yolg'on signal" bosilsa shu kamera va tur uchun chegara oshadi (kam signal).
- Avtomatik jazo yo'q: S.I.A hech qachon baho, bloklash, ota-onaga xabar, "aybdor" ro'yxatini o'zi qilmaydi. Yuz bo'yicha kim janjalga qatnashgani avtomatik yozilmaydi (faqat odam lavhani ko'rib aniqlaydi).
- Signal sonini cheklash: bir kamerada 10 daqiqada ko'pi bilan K ta; tanaffus vaqtida chegara boshqacha (o'yin va yugurish ko'p). Kun oxirida qisqa jamlama.
- Lavha saqlash muddati: 30 kun (tavsiya), keyin o'zi o'chadi, agar direktor hodisani "hujjatlashtirish" uchun belgilamasa.
- Bu modul N5 ni kengaytiradi: N5-01 (maxfiylik hujjati) bajarilmaguncha kod yozilmaydi.

### 4.6 Telegram bot: buyruqlar va rollar
Hozir `telegram_bot.py` da egasi (owner) va "boshqalar" (Gemini suhbat) bor. Uchinchi toifa qo'shiladi: ro'yxatdan o'tgan foydalanuvchilar (rol bilan). Ro'yxatda yo'q odam faqat oddiy suhbat oladi, boshqaruv buyrug'i ishlamaydi.

| Buyruq | Kim | Nima qiladi |
|---|---|---|
| /ulash KOD | har kim | Telegramni reyestrdagi odamga bog'laydi (admin tasdiqlaydi) |
| /yubor Ism Familiya [sinf] | direktor, zavuch | Bolani direktorga yuborish so'rovi (4.7) |
| /qayerda Ism Familiya | direktor, zavuch | Jadval bo'yicha hozir qaysi xona va o'qituvchida |
| /yoqlama [sinf] | o'qituvchi, zavuch | Joriy dars yo'qlamasi, tuzatish tugmalari |
| /bugun | zavuch, direktor | Kunlik yo'qlama va hodisalar jamlamasi |
| /almashtir | zavuch | O'qituvchi almashtirishni kiritish |
| /mehmon Ism, kim bilan, qachongacha | qorovul, zavuch | Mehmon ro'yxatiga yozish |
| /hodisa | direktor, zavuch | Ochiq signallar ro'yxati |
| /sinf, /blok, /och, /dars | o'qituvchi (o'z xonasi) | Sinf kompyuterlarini boshqarish (N0-N1, o'zgarmaydi) |
| /tizim | IT admin | Server, kamera, UPS, kompyuterlar holati |
| /qoidalar, /rejim | direktor | Signal chegaralari, tungi rejim, kuzatish/bloklash rejimi |

Qoida: tugma bosilganda Telegram id rolga mos kelishi tekshiriladi (faqat o'sha odam). Hamma buyruq `audit_log` ga yoziladi.

### 4.7 Direktordan o'qituvchiga uzatish ("bolani direktorga yubor")
Misol: direktor "/yubor Vali Aliyev 5-A" yoki oddiy matn "Vali Aliyevni direktorga yuboring" deydi.
1. S.I.A bolani reyestrdan topadi. Bir nechta mos bo'lsa direktorga tugmalar bilan ro'yxat chiqaradi ("Vali Aliyev 5-A / Vali Aliyev 7-B").
2. Jadvaldan hozirgi dars: `who_has_class` -> o'qituvchi, xona (almashtirish va kichik guruh hisobga olinadi).
3. O'qituvchiga Telegramda: "Direktor 5-A sinfdan Vali Aliyevni chaqirmoqda. [Yubordim] [Hozir bo'lmaydi]". Sababi yozilmaydi (direktor o'zi aytmasa).
4. O'qituvchi javobi direktorga: "Karimova M. 14:07 da yubordi" yoki "Hozir bo'lmaydi: nazorat ishi".
5. Javob bo'lmasa: 2 daqiqadan keyin o'qituvchiga eslatma, 4 daqiqadan keyin zavuchga (yoki sinf rahbariga) va direktorga "javob yo'q".
6. Tanaffusda: keyingi dars o'qituvchisi va sinf rahbariga boradi. Dars yo'q (jadvalda bo'sh) bo'lsa: sinf rahbariga.
7. Kompyuter xonasida (ixtiyoriy, o'qituvchi tasdig'i bilan): Veyon TextMessage orqali shu bolaning kompyuterida qisqa xabar ko'rsatish. Bola uyaltirilmasligi uchun matn neytral: "Direktorga boring".
8. Hamma qadam `relay_log` ga yoziladi (kim so'radi, kimga ketdi, qachon javob).

### 4.8 Sinf kompyuterlarini boshqarish (mavjud)
N0-N3 dagi tizim: Node agent (port 3010) + Veyon + kamera sahifasi + winwatch. Bu modulda yangilik: xonalarga bog'lash (4.2 dagi `rooms`), kamera so'rovi javobi faqat shu xona o'qituvchisiga (N4-03), qaytadan yoqilganda avtomatik ochish (8-bo'lim). Grok Bot bilan 17.12.2026 da sinalgan hamma sinf boshqaruvi imkoniyatlari (Boshqaruv paneli, o'yin yasash rejimi, faqat ruxsat etilgan sayt, yangi guruh, baholar, dars tugadi, tiklanish): **16-bo'lim**. Qoidalar manbasi: `sinf-boshqaruvi-qoidalari.md`.

### 4.9 Tizim sog'lig'i (doimiy kuzatuv)
- S.I.A har 30 soniyada tekshiradi: Node, NVR/kameralar (oqim bor-yo'qligi), disk joyi, server harorati, UPS holati (batareyada ishlayaptimi), kompyuterlar soni, Telegram aloqasi.
- Muammo bo'lsa IT adminga xabar (masalan, "Kirish kamerasi 3 daqiqadan beri javob bermayapti").
- Kuniga bir marta "tizim ishlayapti" qisqa hisoboti.

## 5. Ma'lumotlar bazasi

Hozir: SQLite (`data\classroom.db`). Tavsiya:
- M1-M3 bosqichlarida SQLite (WAL rejimi) yetadi: bitta server, kam yozuv.
- Video ishchilari ko'p oqimda yozsa va butun maktab ulansa PostgreSQL ga o'tamiz (M5). Shu sababli bazaga kirish `store.py` orqali bo'lsin va to'g'ridan-to'g'ri SQL kodi hamma joyga yoyilmasin.
- Zaxira: har kecha nusxa (boshqa diskka), shifrlangan.

Asosiy jadvallar (nomi taxminiy):
- people, roles, user_roles (Telegram id bilan), consents (kim, nima uchun, sana, hujjat raqami)
- rooms, subjects, bell_schedule, timetable, substitutions, calendar
- attendance_sessions, attendance_marks (avto natija, tuzatgan odam, yakuniy)
- face_templates (shifrlangan embedding, odam id, rozilik id)
- guests (ism, kim bilan, muddat), cameras (nomi, joyi, rtsp manzili, maqsadi), alerts, incidents (signal turi, kamera, vaqt, ishonch, lavha yo'li, qaror: kim, nima)
- relay_log (chaqiruv oqimi)
- events (N0-05 dagi jadval, kamera ustunlari bilan kengayadi), audit_log, retention_jobs
- Mavjud: lessons, students, work (dars sayti), sessions, checks (N1).

Maxfiy ma'lumot (yuz shablonlari, lavhalar) alohida shifrlangan papkada/jadvalda, kalit .env da emas, alohida kalit faylda.

## 6. Arxitektura

```
[IP kameralar] --PoE--> [Switch] --> [NVR] (uzluksiz yozuv, N kun)
                                     |  RTSP (sub-oqim tahlil uchun)
                                     v
[Video server (GPU)]  vision ishchilari: yuz, odam, xulq   ---> S.I.A (Python miya)
                                                                  |- Telegram bot
[Sinf PC lari] <--Veyon-- [Node agent] <--HTTP--------------------|- Veb (o'qituvchi/zavuch/direktor)
                                                                  |- Baza (SQLite -> PostgreSQL)
                                                                  |- Jadval, reyestr, yo'qlama, relay
[UPS] -> server, NVR, switch, router    [Watchdog/health]
```

Komponentlar:
- **Video server**: S.I.A ishlaydigan kompyuter. Tavsiya: maxsus server, NVIDIA GPU bilan (video tahlil uchun). Yuz tanish va odam aniqlash GPU da bir necha marta tezroq va ko'p kamerani ko'taradi. Faqat CPU bilan kam kamera va sekin ishlash mumkin, lekin tavsiya etilmaydi.
- **NVR / IP kameralar**: kameralar RTSP (yoki ONVIF) beradi. NVR uzluksiz yozuvni saqlaydi. S.I.A NVR dan RTSP sub-oqimni oladi (past o'lcham, tez tahlil) va signal paytida asosiy oqimdan lavha kesadi. Kamera markasi/NVR modeli hozircha noma'lum (14-bo'lim).
- **S.I.A (Python)**: miya. Reyestr, jadval, qoidalar, Telegram, hisobot, qarorlar. Vision ishchilari alohida jarayonlar (servis), S.I.A ga hodisa yuboradi.
- **Node agent**: faqat sinf kompyuterlari (Veyon, blok/och, kamera sahifasi, winwatch). N2 qarori o'zgarmaydi: Node agent bo'lib qoladi.
- **Baza**: SQLite hozir, PostgreSQL butun maktab uchun.
- **Tarmoq**: tavsiya, kameralar alohida VLAN da (masalan, 192.168.10.x), internetga chiqmaydi. S.I.A serveri ikkala tarmoqni ko'radi. Sinf kompyuterlari hozirgidek 192.168.0.x.

Papka tuzilmasi (taklif, S.I.A ichida):
```
sia\people.py        reyestr
sia\timetable.py     jadval, who_has_class
sia\relay.py         "direktorga yubor" oqimi
sia\roles.py         rollar va ruxsatlar
sia\attendance.py    yo'qlama mantig'i (modelsiz qismi)
sia\vision\          rtsp.py, faces.py, persons.py, behaviour.py (video ishchilari)
sia\alerts.py        signal -> kimga, tugmalar
sia\health.py        tizim sog'lig'i
sia\privacy.py       saqlash muddati, o'chirish, audit
sia\nazorat.py       Node agent bilan aloqa (N0)
```

Alternativ (o'zimiz hammasini yozmaslik uchun): Frigate (ochiq NVR/obyekt aniqlash) va CompreFace yoki Double Take (yuz tanish) tayyor vositalari bor. Ularni ham ko'rib chiqish mumkin: S.I.A faqat ularning hodisalarini oladi va qarorlarni boshqaradi. Tanlov M0-04 da (kichik sinov bilan).

## 7. Video usullari va aniqlik chegaralari (halol)

Ochiq manbali variantlar:

| Vazifa | Variantlar | Qisqa izoh |
|---|---|---|
| Yuz topish va tanish | InsightFace (SCRFD + ArcFace), face_recognition (dlib), OpenCV YuNet + SFace | InsightFace aniqroq va tez, lekin tayyor model fayllari faqat tadqiqot/notijorat uchun berilgan bo'lishi mumkin: ishlatishdan oldin litsenziyani tekshirish shart. face_recognition oddiy, lekin eskirgan va aniqligi pastroq, Windows da dlib o'rnatish qiyin. OpenCV YuNet/SFace litsenziyasi qulay (Apache 2.0), aniqligi o'rtacha. |
| Odam aniqlash | YOLO oilasi (Ultralytics YOLO: AGPL-3.0 yoki pullik litsenziya), YOLOX, RT-DETR (Apache 2.0), MediaPipe | Litsenziyani tekshirish: AGPL kodni ochiq qilish talabini keltirishi mumkin. |
| Kuzatuv (track) | ByteTrack, DeepSORT | Bir odamni kadrlar orasida ketma-ket ushlash |
| Janjal/zo'ravonlik belgisi | Tadqiqot modellari (RWF-2000, Real Life Violence kabi ochiq to'plamlarda o'qitilgan video klassifikatorlar), poza (pose) + harakat tezligi + yaqinlik qoidalari | Tayyor "maktab uchun" ishonchli model yo'q. O'zimiz sinab, chegarani sozlaymiz. |
| Video olish | FFmpeg, OpenCV (RTSP), GStreamer | Sub-oqim tahlil, asosiy oqim lavha uchun |

Aniqlik chegaralari (ochiq aytamiz, foiz va'da qilmaymiz):
- Yuz tanish: yaxshi yorug'lik, yuz kamerani ko'rib turganda, kadrdagi yuz yetarlicha katta bo'lganda yaxshi ishlaydi. Yomonlashadi: yon yoki yuqoridan burchak, orqaga yorug'lik (kirish eshigi), harakatda xira kadr, niqob/shapka, kichik yuz (uzoq kamera). Kichik yoshli bolalar (boshlang'ich sinf) yuzi tez o'zgaradi va bir-biriga o'xshash, aka-uka/egizaklar adashtiradi. Shuning uchun nomzodlar faqat shu sinf bilan cheklanadi, noaniq natija "yo'q" emas "noaniq" bo'ladi, o'qituvchi tuzatadi, shablonlar vaqti-vaqti bilan yangilanadi.
- Begona aniqlash: "bazada yo'q yuz" ham ota-ona, ta'mirchi, yangi xodim, yoki shunchaki yomon kadr bo'lishi mumkin. Yolg'on signal ko'p bo'ladi. Shuning uchun birinchi bosqichda odam (qorovul) tasdiqlaydi.
- Janjal aniqlash: eng zaif joy. O'yin, kurash, sport, quvlashmachoq, qattiq quvonch janjalga o'xshaydi. Laboratoriyada ko'rsatilgan natijalar real maktab kamerasida pasayadi (burchak, to'sqinlik, sifat). Yolg'on signal ham, o'tkazib yuborish ham bo'ladi. S.I.A kafolat bermaydi, "belgi" beradi. Odam hal qiladi.
- Yo'qlama aniqligi va signal sifatini sinov davrida O'LCHAYMIZ (haqiqiy kunlarda, o'qituvchi tuzatishlari bilan). Maqsad (va'da emas): to'g'ri tanish yuqori, noto'g'ri tanish (boshqa bola deb adashish) juda past. Aniq raqamli maqsadni pilot oldidan Muhammad bilan kelishamiz va natijaga qarab kengaytiramiz yoki to'xtatamiz.
- Tashqi AI (bulutdagi model) ga rasm/video yuborilmaydi. Hammasi serverda.

## 8. Quvvat va avtoyonish

Maqsad: elektr o'chib, qaytganda tizim odamsiz o'zi tiklansin, sinf kompyuteri qulfda qolmasin.

1. **UPS**: server, NVR, switch va router UPS ga ulanadi. Kamida elektr uzilishida bir necha daqiqa (aniq vaqt quvvatga qarab) va toza o'chirish uchun yetarli bo'lsin. UPS server bilan USB/tarmoq orqali bog'lanadi (Windows da UPS dasturi, Linux da NUT yoki apcupsd): batareya past bo'lsa server o'zi toza o'chadi.
2. **BIOS**: serverda va (agar bo'lsa) boshqa doimiy kompyuterlarda "Restore on AC Power Loss" / "AC Power Recovery" = "Power On" (yoki "Last State"). Shunda elektr qaytganda server o'zi yonadi.
3. **Yonish tartibi**: router va switch -> NVR -> server. Server yonganda tarmoq hali tayyor bo'lmasligi mumkin, shuning uchun S.I.A servislari tarmoq va NVR ni kutadi (qayta urinish tsikli, 30-60 soniya oraliq). Vaqt (NTP) to'g'ri bo'lishi kerak.
4. **Servislar**:
   - Windows: NSSM (yoki Task Scheduler "ishga tushishda" + yiqilsa qayta yoqish) bilan: Node (port 3010), S.I.A Telegram bot, S.I.A veb (port 8765), vision ishchilari. Tizimga kirishni kutmaydigan servis sifatida.
   - Linux: systemd, `Restart=always`, `After=network-online.target`.
5. **Watchdog**: har servis /health beradi; S.I.A uni tekshiradi; javob yo'q bo'lsa qayta yoqadi va IT adminga xabar beradi. Tashqi tekshiruv: kuniga "tizim ishlayapti" xabari kelmasa, Muhammad biladi.
6. **Qayta yoqilganda sinf kompyuterlari**: S.I.A ishga tushganda birinchi ish: hamma kompyuterlarda ScreenLock ni olib tashlash (veyon-cli feature stop <ip> ScreenLock) va IT adminga "N ta qulf ochildi" xabari. Bu "kompyuter qulfda qolmaydi" qoidasi (N3-05 ning yuklanishdagi qismi).
7. **O'quvchi kompyuterlari**: Veyon xizmati kompyuter bilan yonadi. Kamera oynasi va winwatch agent esa qayta yoqilgach o'zi ochilmasligi mumkin: IT admin ularni kompyuter ishga tushganda avtoyonishga qo'yadi (Task Scheduler), yoki o'qituvchi "ha" desa S.I.A hammasini qayta yoqadi. O'zbekcha xabar: "Elektr qaytdi. 22/24 kompyuter ulandi. Kamera oynasini yoqaymi?"
8. **Elektr uzilganda kameralar**: NVR UPS da yozishda davom etadi. S.I.A o'chiq bo'lgan vaqtdagi hodisalarni real vaqtda ushlay olmaydi (halol cheklov). Qaytgach "N daqiqa kuzatuv bo'lmadi" hisoboti beriladi. Kerak bo'lsa NVR yozuvini keyin ko'rib chiqish mumkin.
9. **Qayta yoqilgach**: S.I.A navbatdagi darsni jadvaldan aniqlaydi, ochiq chaqiruvlar (relay) va signallar ro'yxatini tiklaydi, dars rejimini avtomatik boshlamaydi (faqat taklif qiladi).
10. **Zaxira**: baza va sozlamalar har kecha boshqa diskka; haftada bir tashqi diskka. Server diski yaxshi holatda (SMART tekshiruv) va iloji bo'lsa ikki disk (RAID1 yoki ikkinchi disk nusxa).
11. **Internet uzilsa**: yerli ishlar (jadval, yo'qlama, blok) davom etadi, Telegram esa internet kelgunicha navbatda kutadi (xabar navbati). Muhim: internet yo'q paytda ogohlantirishlar telefonga bormaydi. Qorovul va zavuch uchun serverdagi ovozli/ekranli signal (post kompyuterida) variant sifatida.
12. **Sinf nazorati tiklanishi** (17.12 qo'shimcha): qayta yoqilganda hamma qulflar, qo'lda qo'yilgan qulf ham, ochiladi; nazorat rejimlari xavfsiz holatga (o'chiq) o'tadi yoki o'qituvchi "Davom ettirish" desa tiklanadi. Tafsilot: 16.10.

## 9. Uskunalar ro'yxati (narxsiz, tekshiruv ro'yxati)

Narxlar yozilmagan. Tanlashdan oldin aniq savollar 14-bo'limda.

- [ ] **Server (video + S.I.A)**
  - [ ] CPU: 8-16 yadro (zamonaviy Intel/AMD).
  - [ ] RAM: 32-64 GB.
  - [ ] GPU: NVIDIA, 8-12 GB video xotira yoki undan ko'p (kamera soniga qarab; nechta oqimni ko'tarishi sinovda o'lchanadi, oldindan raqam va'da qilmaymiz).
  - [ ] Disk: NVMe SSD 1 TB+ (tizim, baza, lavhalar), qo'shimcha zaxira disk (ichki yoki tashqi).
  - [ ] Tarmoq: 1 Gbit port (kameralar uchun ikkinchi port yoki VLAN).
  - [ ] Quvvat manbai ishonchli, sovutish yaxshi, tutun/chang kam joyda, qulflanadigan xonada.
  - [ ] Windows yoki Linux tanlovi (14-bo'lim).
- [ ] **IP kameralar**
  - [ ] ONVIF + RTSP qo'llab-quvvatlaydi, H.264/H.265, PoE.
  - [ ] Kirish: 4 MP yoki undan yuqori, keng dinamik diapazon (WDR, orqaga yorug'lik uchun), yuz balandligida (taxminan 1.5-2 m), kiruvchilarga qarab (tepadan emas).
  - [ ] Koridorlar: 2-4 MP, to'liq koridorni qamrab oladigan joyda.
  - [ ] Sinf (ixtiyoriy, rozilik bilan): old burchakdan o'quvchilar tomon, 4 MP, har sinfga 1 ta.
  - [ ] Hovli/oshxona/zal: keng burchakli.
  - [ ] Tunda ko'rish (IR) kirish va hovlida.
  - [ ] Soni: sonini aniqlash formulasi: kirishlar + koridor bo'limlari + hovli nuqtalari + (ixtiyoriy) sinflar. Hozircha noma'lum.
- [ ] **NVR**
  - [ ] ONVIF/RTSP chiqish, kanal soni kameralar + zaxira.
  - [ ] Maxsus kuzatuv HDD lari (muddat va oqim hajmiga qarab hajm), qo'shimcha disk joyi.
  - [ ] Elektr tiklanganda avtoyonish.
- [ ] **UPS**
  - [ ] Server + NVR + switch + router yuklamasiga mos. Online (double conversion) yoki line-interactive.
  - [ ] USB/tarmoq aloqasi bilan serverni toza o'chirish.
  - [ ] Batareya holatini tekshirish rejasi.
- [ ] **Tarmoq**
  - [ ] PoE switch(lar): kameralar soniga va umumiy PoE quvvatiga mos, boshqariladigan (VLAN).
  - [ ] Cat6 kabellar (uzunlik 90 m dan oshmasin), yorliqlangan.
  - [ ] Router: VLAN va qoidalarni qo'llab-quvvatlaydi, DHCP band qilish (serverga doimiy IP).
  - [ ] Wi-Fi o'quvchilar uchun alohida, kameralar bilan aralashmaydi.
- [ ] **Qorovul posti**: kompyuter yoki planshet (mehmon yozish va ogohlantirish ko'rish), signal uchun ovoz.
- [ ] **Qo'shimcha**: ko'rsatkichli yozuv "Video kuzatuv olib boriladi" (kirish va kuzatuv joylarida), kamera kabinetlari qulfi, serverga kirishni qulflash.

## 10. Huquq va maxfiylik

Bu bo'lim amaliy ro'yxat, huquqiy xulosa emas. Hamma band yurist yoki tegishli organ bilan tekshiriladi. Modda raqamlari yozilmagan.

Asos: O'zbekistonning "Shaxsga doir ma'lumotlar to'g'risida"gi qonuni (2019). Sodda aytganda:
- Shaxsga doir ma'lumotni yig'ish va ishlatish uchun maqsad aniq bo'lishi va odamning roziligi (yoki qonuniy asos) kerak.
- **Biometrik ma'lumot** (yuz shabloni, yuz rasmi tanish uchun) maxsus himoyalanadi. Uning uchun yozma rozilik talab qilinadi.
- Voyaga yetmagan bola uchun rozilikni ota-onasi yoki qonuniy vakili beradi.
- Ma'lumotlar egasining huquqlari bor: nima yig'ilganini bilish, tuzatish, o'chirishni so'rash (qonun shartlari doirasida).
- O'zbekiston fuqarolarining shaxsga doir ma'lumotlari O'zbekiston hududida joylashgan texnik vositalarda saqlanishi talab qilinadi. Shuning uchun server maktabda (yoki O'zbekistondagi ma'lumot markazida) bo'ladi.
- Ma'lumotlar bazasini ro'yxatdan o'tkazish yoki xabar berish talabi bor-yo'qligi va tartibini yurist aniqlaydi.

Amaliy qadamlar (maktab uchun):
1. **Direktor buyrug'i (buyruq)**: video kuzatuv va biometrik yo'qlama joriy etish, javobgar shaxs (ma'lumot himoyasi uchun), kuzatuv joylari, saqlash muddatlari, kirish huquqi bor shaxslar ro'yxati.
2. **Rozilik shakllari**:
   - Ota-ona uchun (yuz bilan yo'qlama va maktab kameralari): nima yig'iladi, nima uchun, qancha saqlanadi, kim ko'radi, qaytarib olish tartibi. Imzo va sana.
   - Xodimlar uchun (yuz tanish va kuzatuv): xuddi shunday.
   - Mehmonlar uchun: kirishda xabarnoma (yozuv) va ro'yxatga olinganlar uchun qisqa rozilik.
   - Rozilik bermagan bola/xodim: yuzi bazaga kiritilmaydi, yo'qlamasi qo'lda. Bu bolaga zarar yoki afzallik keltirmasligi kerak.
3. **Maxfiylik siyosati** (maktab sayti yoki e'lon taxtasida): nima yig'iladi, maqsad, muddat, kim kiradi, murojaat.
4. **Kamera joylari**: kirish, koridor, hovli, oshxona, zal, (rozilik va xabar bilan) sinflar. Hojatxona, kiyim almashtirish xonasi, tibbiyot xonasi va o'qituvchilar xonasida kamera YO'Q. Kamera joylashuvi xaritasi hujjatda.
5. **Saqlash muddatlari (tavsiya, yurist bilan kelishiladi)**:
   - NVR uzluksiz yozuvi: belgilangan qat'iy muddat (masalan, 14-30 kun), keyin ustiga yoziladi.
   - Signal lavhalari/rasmlari: 30 kun, direktor hodisani hujjatlashtirsa ko'proq.
   - Hodisa yozuvlari (matn, vaqt, qaror): 90 kun (N5 bilan bir xil).
   - Yuz shablonlari: odam maktabda bo'lgan davrda; chiqib ketgach yoki rozilik qaytarilsa belgilangan qisqa muddatda (masalan, 30 kun) o'chadi.
   - Yo'qlama yozuvlari: maktab hujjat yuritish qoidalariga ko'ra (ta'lim organlari talabi bilan).
   - Mehmon ro'yxati: muddat o'tgach o'zi o'chadi.
6. **Kim ko'radi**: lavha va rasmlarni faqat direktor va u ruxsat bergan zavuch. IT admin standart holda ko'rmaydi (faqat direktor ruxsati bilan, yozib qo'yiladi). Har ko'rish `audit_log` ga yoziladi. Individual hisoblar, umumiy parol yo'q.
7. **Texnik himoya**: disk shifrlash (BitLocker yoki LUKS), baza va zaxiralar shifrlangan, veb TLS, rolli kirish, ikki bosqichli kirish (iloji bo'lsa), kamera tarmog'i internetsiz.
8. **Telegram haqida**: Telegram serverlari O'zbekiston tashqarisida. Shuning uchun bolalarning rasmi/lavhasini Telegramga yuborish ma'lumot lokalizatsiyasi talabiga zid kelishi mumkin. Tavsiya: Telegramga faqat matn va maktab ichki veb-sahifasiga havola yuboriladi (lavha serverdan, maktab tarmog'i yoki VPN orqali ochiladi). Rasm/lavhani Telegramda yuborish faqat yurist ruxsat bergandan keyin (14-bo'limdagi savol).
9. **Hodisa**: ma'lumot oqib ketsa (yo'qolgan kompyuter, noto'g'ri kirish) harakat rejasi: kim xabar beradi, kimga.
10. **Yuqori tashkilot**: maktab hududiy ta'lim bo'limi (yoki tegishli organ) bilan kelishish kerakmi, aniqlanadi.

## 11. Bosqichlar (qadamlar va tekshiruv)

Har bosqich alohida ishlaydigan dastur (plan.txt "Ish tartibi"). Qadam ID lari: M0-01, M1-01 va hokazo. Muhammad Cursor Agent da bosqichma-bosqich bajaradi (docs\CURSOR-NAZORAT.md uslubida).

### M0 - Tayyorgarlik (kod yo'q yoki juda kam)
| ID | Maqsad | Tekshiruv |
|---|---|---|
| M0-01 | Hujjatlar: direktor buyrug'i, ota-ona va xodim roziligi, maxfiylik siyosati (10-bo'lim). Yurist ko'rib chiqadi. | Imzolangan buyruq va rozilik shakllari bor. Telegram haqidagi qaror yozilgan. |
| M0-02 | Tarmoq inventarizatsiyasi: 37 qurilmaning har biri nima (MAC, ishlab chiqaruvchi, ochiq portlar). Veyonsiz 11 ta: .116 .117 .120 .122 .151 .166 .168 .169 .170 .171 .172. .111 dagi RDP ni yopish yoki cheklash. | Jadval: IP, nom, qayerda, vazifa. Har qurilma tasniflangan. |
| M0-03 | Kamera/NVR auditi: kameralar nechta, qayerda, qaysi marka, NVR modeli, qaysi tarmoqda, RTSP/ONVIF bormi. | Kamera ro'yxati (cameras jadvali uchun) va xarita. Bitta kameradan RTSP oqim VLC da ochiladi. |
| M0-04 | Server va kamera qarori: server tanlash, tayyor vositalar (Frigate/CompreFace) bilan kichik sinov, kamera/NVR yetarlimi. | Sinov: 1 kamera + 1 odam yuzi aniqlanadi. Uskunalar ro'yxati (9-bo'lim) belgilangan. |

### M1 - Asos: reyestr + jadval + Telegram uzatish + avtoyonish
Moslik: N0 (hammasi), N3-04, N3-05, N3-06, N4-01, N4-02, N1-05, N4-03.
| ID | Maqsad | Fayllar / qism | Tekshiruv |
|---|---|---|---|
| M1-01 | Doim yoqiq server: avtoyonish, UPS (borida), servislar, watchdog, "yoqildi" xabari | NSSM/systemd, `sia\health.py` | Elektr o'chirilib yoqilganda 3 daqiqada Node, bot, veb ishlaydi, Telegramga "tizim yoqildi" keladi. |
| M1-02 | Yuklanishda qulflarni ochish | `sia\nazorat.py` (N3-05 ning qismi) | Sinov kompyuterini blok qilib, serverni qayta yoqish: kompyuter ochiq, xabar bor. |
| M1-03 | Odamlar reyestri + import | `sia\people.py`, `store.py` migratsiya, test | 10 ta sinov odam Excel dan yuklanadi, qidiruv ishlaydi. |
| M1-04 | Rollar va Telegram bog'lash | `sia\roles.py`, `telegram_bot.py` (ro'yxatdagi odamlar toifasi) | /ulash KOD; faqat ro'yxatdagi odam buyruq ishlata oladi; auditga yoziladi. N4-02 shu yerda bajariladi. |
| M1-05 | Jadval va xonalar | `sia\timetable.py` | who_has_class to'g'ri javob beradi (almashtirish, smena, tanaffus hisobga olingan). Testlar. |
| M1-06 | "Bolani direktorga yubor" | `sia\relay.py` | Direktor /yubor beradi, to'g'ri o'qituvchiga tugmali xabar boradi, javob direktorga qaytadi, eslatma va zavuchga o'tish ishlaydi. |
| M1-07 | Sinf kompyuterlari xonaga bog'lanadi, kamera so'rovi faqat shu xona o'qituvchisiga | N4-01, N4-03 | Boshqa xona o'qituvchisiga so'rov bormaydi. |
| M1-08 | Tizim sog'ligi (/tizim) va kunlik hisobot | `sia\health.py` | Kamera/NVR/disk holati ko'rinadi; kunlik xabar keladi. |

Bosqich tekshiruvi: bir haftalik pilot, 1-2 sinf, jadval bo'yicha uzatishlar to'g'ri ketadi, bitta elektr uzilishi sinovdan o'tadi.

### M2 - Yuz bilan yo'qlama
Moslik: N1-02, N1-04 (dars boshi/oxiri), N4-04 (hisobot).
| ID | Maqsad | Tekshiruv |
|---|---|---|
| M2-01 | RTSP olish va kamera ro'yxati (cameras), oqim yiqilsa qayta ulanish | `sia\vision\rtsp.py`; kamera 1 soat uzluksiz ishlaydi, uzilsa o'zi ulanadi |
| M2-02 | Yuz ro'yxatga olish (enrolment): rozilik tekshirib, 3-5 rasm, shifrlangan shablon | Faqat roziligi bor odam kiritiladi; rozilik yo'q odam kiritilmaydi (test) |
| M2-03 | Yuz tanish, nomzodlar faqat shu sinf (jadvaldan) | 1 sinf (pilot) bo'yicha "keldi/noaniq/yo'q" hisoblanadi; natijalar baza va logga yoziladi |
| M2-04 | O'qituvchiga yo'qlama ro'yxati Telegramda, tuzatish tugmalari, yakuniy yo'qlama | O'qituvchi tuzatgan natija yakuniy bo'ladi; avto va yakuniy farqi saqlanadi |
| M2-05 | O'lchash: 2 hafta, avto natija vs o'qituvchi tuzatishi | Aniqlik hisoboti Muhammadga; maqsad bilan solishtiriladi (7-bo'lim); keyin kengaytirish yoki to'xtatish qarori |
| M2-06 | Rozilik berilmaganlar uchun qo'lda yo'qlama, kamera yo'q rejimi | Kamera o'chirilsa ham yo'qlama ishlaydi (qo'lda) |
| M2-07 | Saqlash va o'chirish (privacy.py): rozilik qaytarilsa shablon o'chadi | Test: odamni o'chirish buyrug'i shablon va bog'liq ma'lumotni o'chiradi |

### M3 - Begona odam
Moslik: N4-03 (hodisalarni to'g'ri odamga yo'naltirish), N0-05 (events kengayadi).
| ID | Maqsad | Tekshiruv |
|---|---|---|
| M3-01 | Odam aniqlash kirish kamerasida | Kirgan odam sanaladi, soxta signal darajasi o'lchanadi |
| M3-02 | Mehmon ro'yxati (/mehmon) va muddat | Mehmon yoziladi, muddat tugagach o'chadi |
| M3-03 | "Noma'lum yuz" -> qorovulga 3 tugma; tugma natijasi o'rgatadi | Xodim "begona" deb belgilanmaydi (yuzi bazada); yangi odam qorovul tasdig'i bilan |
| M3-04 | Ichkarida muddatdan ortiq va tungi rejim | Dars tugaganidan keyingi sinov (qorovul bilan oldindan kelishib) |
| M3-05 | Ogohlantirish bosqichlari (qorovul -> zavuch -> direktor) | Sinov hodisasi bosqichma-bosqich boradi, javob bo'lsa to'xtaydi |
| M3-06 | 2 hafta o'lchash: yolg'on signal ulushi | Hisobot; chegara sozlanadi |

### M4 - Xulq va janjal belgisi
Moslik: N5-01 (siyosat, birinchi), N5-02, N5-03, N5-04, N5-05.
| ID | Maqsad | Tekshiruv |
|---|---|---|
| M4-01 | Maxfiylik siyosati (N5-01) va buyruq to'ldirilgan, kuzatiladigan joylar belgilangan | Imzolangan hujjat; kod bundan keyin |
| M4-02 | Faqat yozish rejimi (2 hafta): S.I.A signal yozadi, hech kimga yubormaydi, o'qituvchi/zavuch belgilaydi | Belgilangan sinov to'plami; yolg'on signal ulushi hisobi |
| M4-03 | Lavha/rasm saqlash (faqat signalda), muddat bilan o'chirish | Lavha 30 kunda o'zi o'chadi; boshqa vaqt video yozilmaydi |
| M4-04 | Direktorga ogohlantirish: matn + ichki havola + 3 tugma, chastotani cheklash | Sinov signali; "yolg'on signal" bosilsa chegara oshadi |
| M4-05 | Tanaffus/dars rejimlari va kunlik jamlama | Tanaffusda yugurish signal bermaydi (sozlanadi) |
| M4-06 | Chorak ko'rib chiqish: nima yig'ildi, nima o'chdi, shikoyat bormi (N5-05) | Direktor, ota-ona vakili bilan uchrashuv bayoni |

### M5 - Butun maktabga kengaytirish
Moslik: N4-04, N4-05, N4-06, N3-02.
| ID | Maqsad | Tekshiruv |
|---|---|---|
| M5-01 | PostgreSQL ga o'tish (zaxira nusxadan, test bilan) | Ma'lumotlar to'liq, S.I.A xatosiz ishlaydi, qaytish yo'li bor |
| M5-02 | Kamera/xona/sinflarni bittalab ulash, har biri 1 hafta kuzatish rejimida | Har ulashdan keyin hisobot |
| M5-03 | Direktor haftalik hisoboti (ismsiz jamlama) | N4-04 bilan bir xil format |
| M5-04 | Saqlash muddatlari ishga tushiriladi (retention jobs), audit tekshiruvi | Muddati o'tgan lavha va shablon o'chgani tekshiriladi |
| M5-05 | Zaxiradan tiklash mashqi | Zaxiradan serverni boshqa kompyuterda tiklab, ishlatib ko'rish |

## 12. N-qadamlar bilan moslik (qisqa jadval)

| Maktab bosqichi | Mavjud N-qadamlar |
|---|---|
| M1 | N0-01..N0-06, N3-04, N3-05, N3-06, N4-01, N4-02, N4-03, N1-05 |
| M2 | N1-02, N1-04, N4-04 (hisobot) |
| M3 | N4-03, N0-05 (events) |
| M4 | N5-01..N5-05 |
| M5 | N4-04, N4-05, N4-06, N3-02 |

Tartib: N0 -> M1 -> M2 -> M3 -> M4 -> M5. N1 (dars rejimi) va N2 (Node qarori, tozalash) M1 bilan parallel yuradi. N2-04 (snaps siyosati) M0-01 dagi buyruqda hal qilinadi.

## 13. Xavflar

| # | Xavf | Chora |
|---|---|---|
| 1 | Yuz tanish xatosi (bola adashishi, noto'g'ri "yo'q") | Nomzodlar faqat shu sinf, "noaniq" holati, o'qituvchi tuzatadi, jazo yo'q |
| 2 | Janjal signalida ko'p yolg'on | Faqat signal, odam qaror qiladi, chegara sozlanadi, faqat yozish rejimida sinov |
| 3 | Bolalar ma'lumoti (biometrika) oqib ketishi | Shifrlash, audit, kirish cheklovi, internetga chiqmaydigan kamera tarmog'i, minimal saqlash |
| 4 | Telegram orqali rasm/lavha yuborish (chet el serverlari) | Telegramga faqat matn + ichki havola; rasm faqat yurist ruxsati bilan |
| 5 | Rozilik/huquqiy talablar to'liq bajarilmasa | M0-01 bajarilmaguncha M2 dan keyingi modullar yoqilmaydi |
| 6 | Elektr uzilishi | UPS, BIOS avtoyonish, servislar, yuklanishda qulf ochish, NVR yozuvi davom etadi |
| 7 | Bitta server yiqilsa hammasi to'xtaydi | Zaxira, qayta tiklash mashqi, kamera yozuvi NVR da, sinf kompyuterlari qulfsiz qoladi |
| 8 | .111 da RDP ochiq (tarmoqda keraksiz kirish yo'li) | M0-02: yopish yoki faqat IT admin IP dan, kuchli parol, NLA |
| 9 | Noma'lum 11 ta qurilma (zararli/begona qurilma bo'lishi mumkin) | M0-02 inventarizatsiya, kerak bo'lmasa o'chirish |
| 10 | Kameralar bir tarmoqda, parol standart | Alohida VLAN, parollarni almashtirish, firmware yangilash |
| 11 | Node admin PIN va server 0.0.0.0 da (N2-03 dagi xavf) | N2-03 ni M1 dan oldin bajarish tavsiya |
| 12 | Kuzatuvdan ortiqcha foydalanish (obro', ishonch) | Qat'iy rollar, audit, chorak ko'rib chiqish, ota-onalarga ochiq xabar |
| 13 | Ochiq manbali model litsenziyalari (InsightFace modellari, YOLO AGPL) | Litsenziyani M0-04 da tekshirish, kerak bo'lsa litsenziyasi qulay muqobil (YuNet/SFace, RT-DETR) |
| 14 | O'quvchi o'zi soxta so'rov yuborishi (Node API autentifikatsiyasiz) | Blok faqat o'qituvchi "ha" desa (mavjud qoida) |
| 15 | Ish hajmi katta, bitta odam (Muhammad) | Qadamlarni kichik ushlash, birinchi bosqich foydali natija berishi, kerak bo'lsa yordamchi |

## 14. Muhammadga savollar (ochiq)

1. **Kameralar**: hozir nechta kamera bor, qayerda? Yangi kerakmi? Nechta kirish, nechta koridor, nechta sinf (kameralar sinf ichida bo'ladimi)?
2. **NVR**: modeli/markasi? Qaysi tarmoqda (192.168.0.x emas, boshqa)? ONVIF/RTSP beradimi? HDD hajmi, necha kun saqlaydi?
3. **Server**: yangi server olinadimi yoki bor kompyuter? Windows yoki Linux (hozirgi Node, Veyon va PowerShell Windows da; video uchun Linux qulayroq, lekin ikki mashina ham mumkin)? Qayerda turadi, UPS bormi?
4. **Telegram**: direktor va zavuchning Telegram akkaunti bormi? Rasm/lavha Telegramga ketsinmi yoki faqat matn + ichki havola (tavsiya)?
5. **Soni**: maktabda necha o'quvchi, o'qituvchi, xodim? Smena nechta (1 yoki 2)? Hafta 5 yoki 6 kun?
6. **Jadval va reyestr manbasi**: e-maktab yoki Excel dan eksport mumkinmi? O'quvchilar rasmi (hujjat rasmi) bormi?
7. **Yuqori organ**: hududiy ta'lim bo'limidan ruxsat kerakmi? Yurist kim?
8. **Veyonsiz 11 qurilma** nima? .111 RDP nima uchun ochiq?
9. **Sinf ichidagi kameralar**: o'qituvchilar roziligi qanday? (bu eng sezgir qism)
10. **Qorovul**: qorovul smartfonidan foydalanadimi? Post kompyuter bormi?
11. **Tungi rejim**: maktab tunda bo'shmi? Signal kimga boradi?
12. **Byudjet va muddat**: bosqichlar uchun kerak bo'ladigan uskuna ketma-ketligi (avval server+UPS, keyin kamera/GPU).
13. **Yolg'on signal chegarasi**: direktor kuniga nechta signalni ko'rishga tayyor?
14. **Yordam**: Cursor bilan bir o'zi bajaradimi, yoki yordamchi (yana bir o'qituvchi/dasturchi) bormi?

## 15. Ish tartibi

1. M0 bajariladi (hujjat, inventarizatsiya, kamera auditi, uskuna qarori). Kod yozishdan oldin.
2. Har M-qadam uchun Cursor so'rovi docs\CURSOR-NAZORAT.md dagi andoza bo'yicha beriladi (qoidalar o'sha yerda). Bu hujjat va nazorat-roadmap.md o'qiladi.
3. Har bosqich oxirida: ishlayotgan dastur, sinov, git commit, Muhammad tasdig'i.
4. Yangi bosqich boshlanishidan oldin: oldingi bosqich o'lchov natijalari ko'rib chiqiladi (ayniqsa M2, M3, M4 da yolg'on signal va aniqlik).

## 16. Sinf boshqaruvi: Grok Bot bilan sinalgan imkoniyatlar (17.12.2026 qo'shildi)

Manba: `sinf-boshqaruvi-qoidalari.md` (Grok Bot, 17.12.2026 dagi 5-sinf darsi) va `C:\Users\Muhammad\html-quiz` dagi joriy kod (faqat o'qildi: `server.js`, `panel.js`, `admin.html`, `notify.js`, `data.json` sozlamalari). Bu bo'lim 4.8 dagi "Sinf kompyuterlarini boshqarish" modulining to'liq tavsifi. S.I.A shu imkoniyatlarning hammasini o'z ichiga oladi: avval Node agent bilan (N0), keyin kerak bo'lsa o'zi boshqaradi.

Ustunlik qoidasi: sinf qoidalari bo'yicha farq chiqsa, `sinf-boshqaruvi-qoidalari.md` dagi **eng oxirgi** qoida ustun. Muhammad yangi qoida aytsa, o'sha amal qiladi.

### 16.1 Asosiy qoidalar (o'zgarmaydi)
1. **Dars rejimi dars boshida so'raladi**: S.I.A Muhammaddan "bugun nima o'tiladi?" deb so'raydi.
   - **Test**: qat'iy nazorat. Quizdan chiqsa 1 daqiqa blok.
   - **Mavzu**: faqat kuzatish, ekran qat'iy ushlanmaydi.
   - Ikkalasida ham keraksiz narsa (YouTube, o'yin, darsga tegishli bo'lmagan sayt) ochilsa: 1 daqiqa blok va qisqa xabar.
2. Muhammad bilan oddiy o'zbekcha (lotin), qisqa. Dars paytida tez ishlash.
3. Kompyuterlar **o'rin raqami va hostname** (user1-user24) bilan ataladi, IP bilan emas.
4. Kompyuter **hech qachon qulfda qolmaydi**. Har blokdan keyin ochilgani tekshiriladi.
5. Muhammad so'ramasa, o'quvchi kompyuterida jarayon yoki brauzer to'xtatilmaydi, qayta ishga tushirilmaydi.
6. Dars o'rtasida natija va ballar **hech qachon o'chirilmaydi**. Har qanday tozalashdan oldin zaxira olinadi.
7. O'quvchi kompyuterlarining admin login/paroli chatda so'ralmaydi. PIN va sirlar hujjatga yozilmaydi.
8. Shubha bo'lsa, bloklashdan oldin Muhammaddan so'raladi.
9. Bloklash faqat **ism kiritilgan** kompyuterlarga tegishli. Ismsiz kompyuterda blok yo'q, xabar yo'q, baho yo'q.
10. Kuzatuv agentlari: `winwatch` (faol oyna, har 2 soniya, `/api/win`) va `focusquiz` (quiz oynasini oldinga chiqaradi, topilmasa Edge kioskda ochadi). Muhammad so'ramasa boshqa dastur o'rnatilmaydi.
11. Xabarlar hozir `notify.js` orqali webhook bilan Grok Bot rutinasiga boradi. S.I.A da ular S.I.A ga keladi (N0-05, N0-06). Paneldagi "Xabarlar" tugmasi (`notifyOn`) xabarlarni yoqadi/o'chiradi.

### 16.2 Dars boshlanishi
1. Hamma kompyuterlar qulflanadi, Muhammad "tayyor" demaguncha. Tayyor bo'lgach hammasi ochiladi (bu "Hammasini blokla" qo'lda qulfi, 16.4).
2. Tozalashdan oldin `data.json` va `questions.json` zaxirasi (sana bilan).
3. Natijalarni faqat yangi dars boshida tozalash mumkin.
4. Qoidalar (quiz oqimi, brauzer qoidasi, winwatch) bolalar boshlashidan oldin hamma kompyuterlarga yetganini tekshirish.
5. O'rin tekshiruvi ("IP lar to'g'rimi?"): hostname (user1-user24) va joriy IP, Veyon obyektlari ("N-komp", guruh "Lider maktab") bilan o'rin bo'yicha solishtiriladi. Mos kelmagan o'rin o'rin raqami bilan aytiladi. Zaxira usul: nom bo'yicha qidiruv va NetBIOS (`nbtstat`).

O'rinlar (17.12.2026 holati, IP o'zgarishi mumkin, har safar tekshiriladi):

| O'rin | IP | Hostname | Izoh |
|---|---|---|---|
| 1-9 | .148 .107 .108 .106 .159 .109 .144 .139 .157 | user1-user9 | |
| 10 | .117 | user10 | 17.12 da .113 dan .117 ga o'zgargan |
| 11-20 | .130 .143 .110 .154 .156 .132 .105 .150 .112 .103 | user11-user20 | 13-o'rin (.110) va 14-o'rin (.154) kameralari 21-o'rinni ham ko'radi |
| 21 | .111 | user21 | kamerasi yo'q, qarshi kameralar ko'radi |
| 22 | .138 | - | ta'mirda, e'tiborga olinmaydi |
| 23 | .134 | user23 | kamerasi yo'q |
| 24 | .165 | user24 | kamerasi yo'q |

Joylashuv: 1-10 bir devor bo'ylab, 11-20 ikkinchi devor bo'ylab, 21-24 ikkinchi devorga qaragan.

Eslatma: TZ ning 2-bo'limidagi o'qituvchi kompyuteri (.104) va 15.12 dagi ro'yxat eskirgan bo'lishi mumkin. Qoidalarda 17.12 da WebTeacher = 192.168.0.115, quiz manzili `http://192.168.0.115:3010/`. Aniq qiymat har darsda tekshiriladi.

### 16.3 Quiz (test) oqimi
- Aylanma: **3 ta savol -> 2 daqiqa erkin vaqt -> yana 3 ta savol**. Savollar tugasa aralashtirilib qaytadan beriladi.
- Erkin vaqt **har o'quvchiga alohida**, faqat u o'zining 3 ta savolini tugatgach. Hammaga birdan berilmaydi.
- Erkin vaqt taymeri ekranni to'smaydi: **burchakda kichik eslatma**.
- Erkin vaqt tugagach quiz avtomatik ochiladi va oldinga chiqariladi, keyin **15 soniya** muhlat (qat'iy kuzatuv bloklamaydi).
- Level Devil o'yin darajalari olib tashlangan.
- Oqim o'zgarsa ham ballar va natijalar saqlanadi.
- Savollar (5-sinf): juda oddiy; kompyuter savodxonligi, Word, Excel (`=SUM`), HTML asoslari; har savolda 3 variant; fayl kengaytmalari haqida savol berilmaydi.

### 16.4 "Boshqaruv paneli" (admin sahifasidagi `/admin`, `panel.js`)
Har tugma joriy holatni ko'rsatadi (YOQILGAN / O'CHIRILGAN), holat har 3 soniyada yangilanadi. Panel API: `/api/admin/panel/...` (o'qituvchi PIN yoki o'qituvchi IP).

| Tugma | Nima qiladi | Hozirgi holat (kod bo'yicha) |
|---|---|---|
| Hammasini blokla | Hamma o'rinlarni qulflaydi (tasdiq so'raydi). Bu **qo'lda qulf**: muddati o'zi tugamaydi, o'qituvchi ochmaguncha turadi | Bor |
| Hammasini och | Hamma o'rinlarni ochadi, qo'lda qulfni ham oladi | Bor |
| Testni hammaga och | Quiz oynasini oldinga chiqaradi (`focusquiz.ps1`), ochiq bo'lmasa ochadi; 15 soniya muhlat | Bor |
| Qattiq rejim (`strictQuiz`) | Test paytida quizdan chiqsa (boshqa oyna, ish stoli, dastur, o'yin) 1 daqiqa blok + xabar. Erkin vaqtda ishlamaydi | Bor |
| Erkin vaqt (`freeTime`, daqiqa va "har N savoldan keyin") | Burchakdagi kichik taymer, to'liq ekran emas; qaytganda 15 soniya muhlat | Bor |
| YouTube bloki (`youtubeBlock`) | Standart **YOQILGAN**, erkin vaqtda ham. YouTube ochilsa 1 daqiqa blok | Bor |
| Kamera nazorati (`camWatch`, `askFirst`) | Yoqilganda `askFirst` ham yoqiladi: faqat so'rov, o'zi bloklamaydi | Bor |
| Xabarlar (`notifyOn`) | O'qituvchiga xabar yuborishni yoqadi/o'chiradi | Bor |
| O'yin yasash rejimi (`gameMode`) | 16.5 | Bor |
| IP'larni tekshir | O'rinlar jadvali: o'rin, Veyon obyekti, IP, hostname, natija (OK / MOS EMAS / o'chiq), `hosts.json` da yo'q IP va ortiqcha IP | Bor |
| Baholar | Jadval: o'rin, ism, to'g'ri/jami, baho; "CSV yuklab olish" | Bor |
| Yangi dars | Avval zaxira, keyin ballar va javoblar tozalanadi, **ismlar qoladi**. Faqat dars boshida | Bor |
| Dars tugadi | Barcha nazorat o'chiriladi, hamma kompyuterlar ochiladi, natijalar zaxiralanadi | Bor (16.4.3 dagi kamchilik bilan) |
| O'rinlar to'ri (1-24) | Har o'rin: ism, holat (kulrang o'chiq, qizil bloklangan, sariq erkin vaqtda), o'rin bo'yicha blok / och / test | Bor |
| Faqat ruxsat etilgan sayt | 16.6 | **Panelda tugmasi yo'q**, faqat sozlama API orqali |
| Yangi guruh / ismlarni qayta so'rash | 16.7 | **Yo'q**, qilinishi kerak |

#### 16.4.1 Baholash (1-10)
- Eng yuqori baho **9**, 10 hech qachon qo'yilmaydi.
- Umuman ish qilmagan o'quvchi: **2**.
- Formula (kod): `baho = max(1, min(9, round(to'g'ri / jami_savol * 9)))`; javob berilmagan bo'lsa 2.
- Ism kiritmagan (bo'sh) kompyuterlar bahoga kirmaydi.
- CSV: ustunlar `O'rin; Ism familiya; To'g'ri; Jami; Baho`, ajratuvchi `;`, UTF-8 BOM (Excel uchun), fayl nomi `baholar-YYYYMMDD.csv`.

#### 16.4.2 Dars oxiri tekshiruv ro'yxati
- [ ] Server ishlayaptimi (`/health`), `studentUrl` WebTeacher ning joriy IP siga to'g'rimi?
- [ ] Zaxira nusxa olindimi (`data.json`, `questions.json`)?
- [ ] O'rinlar tekshirildimi (hostname va Veyon "N-komp")?
- [ ] Hamma kompyuterlarda yangi qoida bormi (qattiq rejim, faqat YouTube taqiqi, 3 savol + 2 daqiqa erkin vaqt)?
- [ ] Erkin vaqt taymeri burchakda kichik eslatmami?
- [ ] Kamerasi yo'q o'rinlar (21, 23, 24) uchun qarshi kameralar ishlayaptimi?
- [ ] O'qituvchi kamerasi (`/teacher`) ishlayaptimi?
- [ ] Dars oxirida hamma kompyuterlar ochiqmi?

#### 16.4.3 "Dars tugadi" uchun talab
Hozir "Dars tugadi" quyidagilarni o'chiradi: `enabled`, `strictQuiz`, `camWatch`, `freeTime`, `webWatch`, `gameMode`; so'rovlarni tozalaydi; zaxira oladi; hammasini ochadi. Lekin **`allowOnly` (ruxsat etilgan sayt rejimi) va `youtubeBlock` o'chirilmaydi**. Talab: "Dars tugadi" hamma rejimlarni, jumladan `allowOnly` ni o'chiradi, keyin ochilganini o'rinlar bo'yicha tekshiradi va "24 tadan N tasi ochiq" deb xabar beradi.

### 16.5 "O'yin yasash rejimi"
- Ruxsat: **Cursor, AI va hujjatlar uchun brauzer**. Yoqilganda qattiq rejim, kamera nazorati va "chiqib ketish" nazorati o'chadi.
- Blok (1 daqiqa) + xabar: **YouTube**, **Roblox**, yoki **o'zining lokal o'yinini 2 daqiqadan ko'p uzluksiz o'ynash**.
- O'z o'yini hisoblanadi: Python/pygame/Godot oynasi yoki brauzerda lokal fayl (`file:`), `localhost`, `127.0.0.1`, `index.html`, Live Server.
- Hisoblagich faqat **Cursor/muharrirga qaytganda** nolga tushadi. Boshqa oynaga o'tish hisoblagichni to'xtatadi; o'yinga 30 soniya ichida qaytsa davom etadi.
- Xabarda: o'quvchi ismi, o'rni (N-o'rin) va sabab. Masalan: "Jasur (5-o'rin) o'z o'yinini 2 daqiqadan ko'p o'ynadi - 1 daqiqaga bloklandi".
- Eslatma: qoidalarga ko'ra odatdagi darsda taqiqlangan faqat YouTube; Roblox bloklanishi faqat shu rejimga tegishli.

### 16.6 "Faqat ruxsat etilgan sayt" (masalan, Terminus)
- Kalit so'z ro'yxati (hozir bitta kalit so'z, `allowOnly`): o'qituvchi o'zgartira oladi (masalan `terminus`). Bo'sh bo'lsa rejim o'chiq.
- Ruxsat: brauzerning faol oynasi sarlavhasida shu kalit so'z bo'lsa. Veyon qulf oynasi hisobga olinmaydi.
- Muhlatlar: rejim yoqilgandan keyin **60 soniya**; blokdan chiqqandan keyin muhlat; yangi vkladka yoki qidiruv sahifasi uchun **20 soniyagacha** qisqa o'tish muhlat.
- Boshqa har qanday oyna: 1 daqiqa blok + sabab, masalan "Terminus'dan chiqib Roblox ochdi". Bir xil kompyuter 60 soniyada qayta bloklanmaydi.
- Rejim yoqilganda "O'yin yasash rejimi" o'chadi.
- S.I.A uchun talab: panelda tugma va kalit so'z maydoni; bir nechta kalit so'z (ro'yxat) bo'lishi mumkin; ismsiz kompyuterga tegmaslik.

### 16.7 "Yangi guruh / ismlarni qayta so'rash" (talab, hali yo'q)
Yangi guruh kelganda:
1. Avvalgi guruh natijalari zaxiralanadi (sana va guruh nomi bilan) va baholar CSV si saqlanadi.
2. Ism va ballar tozalanadi (faqat zaxira muvaffaqiyatli bo'lsa).
3. Hamma kompyuterlarda ism kiritish sahifasi ochiladi.
4. Ism kiritilguncha kompyuter **bloklanmaydi**: ism sahifasi ruxsat etilgan oyna hisoblanadi va muhlat beriladi.
5. Keyingi hamma xabarlarda yangi ismlar ishlatiladi; ism kiritmagan o'rin "N-o'rin (ism yo'q)" deb ko'rsatiladi.
6. Natija: "N ta o'rinda ism kiritildi, M ta kiritilmadi (o'rinlar ro'yxati)".
Panelda alohida tugma, tasdiq oynasi bilan.

### 16.8 Kamera kuzatuvi (17.12 qoidalari)
1. Bloklash **faqat so'rab**: avval Muhammadga o'quvchi ismi, o'rni va sababi aytiladi. U "ha" desa 1 daqiqaga bloklanadi.
2. So'rov faqat bosh kamerada **8 soniya yoki undan ko'p** ko'rinmasa yuboriladi.
3. Bloklash sababi emas: yon tomonga qarash, ekranga juda yaqin o'tirish, o'qituvchiga qarash.
4. Matn: qoidalarda **"kamerada bosh ko'rinmay qoldi"**. "Turdi" yoki "o'rnidan turdi" hech qachon yozilmaydi. (Oldingi hujjatlardagi "bosh kameradan yo'qoldi" bilan ma'nosi bir xil; oxirgi qoida matni ishlatiladi.)
5. **O'qituvchi joyida bo'lmasa** (`/api/teacher-cam`) o'quvchilar bo'yicha kamera so'rovlari to'xtatiladi; qaytgach 20 soniyadan keyin davom etadi.
6. Kamerasi yo'q o'rinlar qarshi kameralar orqali: 21-o'rin uchun cam13 (.110) va cam14 (.154); 23-o'rin uchun 16-o'rin kamerasi (.132); 24-o'rin uchun .161 va 17-o'rin (.105). Qarshi kameralardan **birortasi** ko'rsa, o'quvchi joyida hisoblanadi. Qarshi kamera o'zi hech qachon bloklamaydi (`proxyLock` = false).
7. Ortiqcha so'rovlarga qarshi: 60 soniyada 6 tadan ko'p hodisa bo'lsa kamera kuzatuvi o'zi o'chadi va xabar beradi; oxirgi 3 soniyada sichqoncha/klaviatura ishlatilgan bo'lsa so'rov yo'q; blok yoki ochilishdan keyin 20 soniya so'rov yo'q; bir o'quvchiga 60 soniyada ko'pi bilan 1 so'rov.
8. Faqat yoqilgan va ishlayotgan kompyuterlar kuzatiladi. Ism kiritilmagan kompyuter kuzatilmaydi.
9. Yuzni tanish faqat direktor va ota-onalarning yozma roziligi bilan (10-bo'lim). Video saqlanmaydi.
10. Qarshi kamera rasmi ishonchsiz bo'lsa, so'rovdan oldin tekshiriladi va shubha aytiladi.

### 16.9 Xabarlar shakli
- Har xabar bitta qisqa o'zbekcha qator: **ism va o'rin (N-o'rin)**. IP yozilmaydi.
- Namunalar:
  - `Eldor Anorboyev (9-o'rin) testdan chiqib ish stoliga o'tgani uchun 1 daqiqaga bloklandi.`
  - `Jasur ... (N-o'rin) YouTube ochgani uchun 1 daqiqaga bloklandi.`
  - `Akmaljon Raximov (21-o'rin): kamerada bosh ko'rinmay qoldi. 1 daqiqaga bloklaymi?`
- Hozirgi kodda ba'zi xabarlar hali IP bilan yuboriladi (kamera so'rovi va oddiy sayt bloki). S.I.A ularni o'rin raqamiga aylantiradi.

### 16.10 Elektr uzilgandan keyin toza tiklanish
Talab (8-bo'limga qo'shimcha):
1. Server xizmat sifatida o'zi qayta yonadi (8-bo'lim).
2. Ishga tushganda avval zaxiradan `data.json` o'qiladi; fayl buzilgan bo'lsa oxirgi sog'lom zaxira olinadi va xabar beriladi.
3. **Hamma qulflar ochiladi**, qo'lda qo'yilgan qulf ("Hammasini blokla") ham. Keyin o'rinlar bo'yicha tekshiriladi.
4. Nazorat rejimlari **xavfsiz holatga** o'tadi (o'chiq): qattiq rejim, kamera, o'yin yasash, ruxsat etilgan sayt, erkin vaqt. YouTube bloki standart holatda qoladi.
5. O'qituvchiga xabar: "Elektr qaytdi. Server ishga tushdi. N ta qulf ochildi. Nazorat o'chiq. Davom ettiraymi?" [Davom ettirish] bosilsa uzilishdan oldingi rejimlar tiklanadi.
6. Natijalar, ismlar va ballar saqlanadi.

Hozirgi kod holati: server ishga tushganda muddatli qulflar 3 soniya ichida ochiladi, lekin **qo'lda qo'yilgan qulflar ochilmaydi**; rejimlar `data.json` dan avvalgidek tiklanadi (xavfsiz holatga o'tmaydi). Bu talabga moslashtirilishi kerak.

### 16.11 Kodda topilgan muammolar (17.12, faqat o'qib tekshirildi)
| # | Muammo | Qayerda | Nima qilish kerak |
|---|---|---|---|
| 1 | Sozlamani o'zgartirish so'rovi xato beradi: `ReferenceError: k is not defined`. `for` tsiklining tanasi yo'q, keyingi qator tsikldan tashqarida `k` ni ishlatadi. Sintaksis to'g'ri, lekin `/api/admin/config` ishlamaydi, ya'ni panel tugmalari sozlamani o'zgartira olmaydi. Server jurnalida shu xato bor (17.12, 09:51:57) | `server.js`, config ishlovchisi | `for` tsikliga qavs qo'yish; tuzatgach panel tugmalarini sinash |
| 2 | Server ishga tushganda PIN jurnalga yoziladi (`server-out-panel.log` da ham) | `server.js` | PIN ni jurnalga yozmaslik (N2-03) |
| 3 | "Dars tugadi" `allowOnly` va `youtubeBlock` ni o'chirmaydi; `data.json` da `allowOnly` = terminus qolgan | `panel.js` | 16.4.3 |
| 4 | Qo'lda qulf qayta yoqilganda ochilmaydi | `server.js` | 16.10 |
| 5 | `killEdge` yoqilgan: quiz ochishda Edge `taskkill /F` bilan yopiladi | `server.js` | Muhammad qarori (eski xavf) |
| 6 | "Yangi guruh" oqimi yo'q | - | 16.7 |

### 16.12 Bosqichlarga qo'shimcha
| ID | Maqsad | Tekshiruv |
|---|---|---|
| M1-09 | S.I.A panel holatini va API ni biladi: /sinf javobida rejimlar (qattiq, erkin, YouTube, kamera, xabarlar, o'yin yasash, ruxsat etilgan sayt) va o'rinlar holati | Telegramda /sinf rejimlarni ko'rsatadi; panel bilan bir xil |
| M1-10 | 16.11 dagi 1-muammo tuzatiladi (Muhammad tasdig'i bilan), keyin panel sinovi | Har panel tugmasi sozlamani o'zgartiradi, xato yo'q |
| M1-11 | Qayta yoqilganda toza tiklanish (16.10) | Serverni qayta yoqish: hamma qulf ochiq, rejimlar o'chiq, "Davom ettiraymi?" so'rovi |
| M1-12 | Xabarlar ism va o'rin bilan, IP siz; S.I.A ga keladi | Sinov bloki: xabarda ism va N-o'rin bor |
| M1-13 | "Dars tugadi" hamma rejimni o'chiradi va ochilganini tekshiradi | Ruxsat etilgan sayt rejimi yoqilgan holda "Dars tugadi": rejim o'chadi, hammasi ochiq |
| M1-14 | "Yangi guruh" oqimi (16.7) | Zaxira bor, ismlar tozalangan, ism kiritilguncha blok yo'q, yangi ismlar xabarlarda |
| M1-15 | "Faqat ruxsat etilgan sayt" panelda: tugma va kalit so'z | Terminus dan chiqsa 1 daqiqa blok + sabab; 60 soniya va 20 soniya muhlatlar ishlaydi |
