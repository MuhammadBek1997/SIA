from html import escape

QUESTIONS: list[tuple[str, tuple[str, str, str], int]] = [
    ("Qaysi teg sahifa nomini beradi?", ("<title>", "<name>", "<head>"), 0),
    ("Matnni qalin qiladigan teg qaysi?", ("<b>", "<i>", "<p>"), 0),
    ("Havola yaratish uchun qaysi teg kerak?", ("<a>", "<link>", "<url>"), 0),
    ("Rasm qo'yish uchun qaysi teg ishlatiladi?", ("<img>", "<picture>", "<src>"), 0),
    ("Eng katta sarlavha qaysi?", ("<h1>", "<h6>", "<header>"), 0),
    ("Ro'yxat elementi qaysi teg?", ("<li>", "<ul>", "<list>"), 0),
    ("Paragraf qaysi teg bilan yoziladi?", ("<p>", "<br>", "<text>"), 0),
    ("Jadval qatori qaysi teg?", ("<tr>", "<td>", "<table>"), 0),
    ("Jadval katagi qaysi teg?", ("<td>", "<tr>", "<th>"), 0),
    ("Formadagi tugma qaysi teg?", ("<button>", "<click>", "<submit>"), 0),
    ("Matn kiritish maydoni qaysi?", ("<input>", "<field>", "<text>"), 0),
    ("Yangi qator qaysi teg?", ("<br>", "<hr>", "<nl>"), 0),
    ("Gorizontal chiziq qaysi teg?", ("<hr>", "<line>", "<br>"), 0),
    ("Tartibsiz ro'yxat qaysi teg?", ("<ul>", "<ol>", "<li>"), 0),
    ("Tartibli ro'yxat qaysi teg?", ("<ol>", "<ul>", "<li>"), 0),
    ("Sahifa asosiy qismi qaysi teg?", ("<body>", "<html>", "<main>"), 0),
    ("CSS ni ulash qaysi teg?", ("<link>", "<style>", "<css>"), 0),
    ("Ichki uslub qaysi tegda yoziladi?", ("<style>", "<css>", "<design>"), 0),
    ("JavaScript qaysi tegda yoziladi?", ("<script>", "<js>", "<code>"), 0),
    ("Izoh HTML da qanday boshlanadi?", ("<!--", "//", "/*"), 0),
    ("Bo'sh havola manzili qaysi atribut?", ("href", "src", "link"), 0),
    ("Rasm manzili qaysi atribut?", ("src", "href", "alt"), 0),
    ("Rasm chiqmasa ko'rinadigan matn qaysi?", ("alt", "title", "name"), 0),
    ("Sahifa tilini qaysi atribut beradi?", ("lang", "type", "charset"), 0),
]


def quiz_page(number: int) -> str:
    if number < 1 or number > len(QUESTIONS):
        raise ValueError("Bunday savol yo'q.")
    question, options, _correct = QUESTIONS[number - 1]
    buttons = []
    for index, option in enumerate(options, start=1):
        buttons.append(
            "<button type='button' onclick='this.parentElement.dataset.pick=this.textContent'>"
            f"{index}. {escape(option)}</button>"
        )
    return f"""<!DOCTYPE html>
<html lang="uz">
<head>
  <meta charset="utf-8">
  <title>{number}-komp</title>
  <style>
    body {{ margin: 0; font-family: "Segoe UI", sans-serif; background: #f4f1ea; color: #1c1917; }}
    main {{ max-width: 720px; margin: 32px auto; padding: 24px; }}
    .num {{ font-size: 64px; font-weight: 700; }}
    button {{ display: block; width: 100%; text-align: left; margin: 8px 0; padding: 12px; font: inherit; }}
    #board[data-pick] {{ outline: 4px solid #166534; }}
  </style>
</head>
<body>
  <main>
    <div class="num">{number}-komp</div>
    <p>HTML savoli</p>
    <h1>{escape(question)}</h1>
    <div id="board">{''.join(buttons)}</div>
  </main>
</body>
</html>
"""
