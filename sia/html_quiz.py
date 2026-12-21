"""HTML quiz for one classroom computer. Options are shuffled on every page load and checked on the server."""

import random
import secrets
import threading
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


ROUND_LIMIT = 500
_rounds: dict[str, tuple[int, tuple[int, ...]]] = {}
_rounds_lock = threading.Lock()


def new_round(number: int, rng: random.Random | None = None) -> tuple[str, list[str], int]:
    """Shuffle the options for computer `number`. Returns ticket, shown options and the correct position."""
    if number < 1 or number > len(QUESTIONS):
        raise ValueError("Bunday savol yo'q.")
    _question, options, correct = QUESTIONS[number - 1]
    order = list(range(len(options)))
    (rng or random.SystemRandom()).shuffle(order)
    shown = [options[index] for index in order]
    position = order.index(correct)
    ticket = secrets.token_urlsafe(12)
    with _rounds_lock:
        while len(_rounds) >= ROUND_LIMIT:
            _rounds.pop(next(iter(_rounds)))
        _rounds[ticket] = (number, tuple(order))
    return ticket, shown, position


def check_answer(number: int, ticket: str, pick: int) -> tuple[bool, str]:
    """One answer per page load. Returns (correct, picked text). Raises ValueError for an old ticket."""
    with _rounds_lock:
        saved = _rounds.get(ticket)
        if saved is None or saved[0] != number:
            raise ValueError("Sahifa eskirgan. Yangilang.")
        _rounds.pop(ticket)
    _question, options, correct = QUESTIONS[number - 1]
    order = saved[1]
    if pick < 0 or pick >= len(order):
        raise ValueError("Bunday variant yo'q.")
    return order[pick] == correct, options[order[pick]]


def quiz_page(number: int, rng: random.Random | None = None) -> str:
    ticket, shown, _position = new_round(number, rng)
    question = QUESTIONS[number - 1][0]
    buttons = []
    for index, option in enumerate(shown):
        buttons.append(
            f"<button type='button' data-pick='{index}'>{index + 1}. {escape(option)}</button>"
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
    #result {{ font-size: 28px; font-weight: 700; min-height: 1.4em; }}
    .ok {{ color: #166534; }}
    .bad {{ color: #b91c1c; }}
  </style>
</head>
<body>
  <main>
    <div class="num">{number}-komp</div>
    <p>HTML savoli</p>
    <h1>{escape(question)}</h1>
    <div id="board">{''.join(buttons)}</div>
    <p id="result"></p>
  </main>
  <script>
    const board = document.getElementById("board");
    const result = document.getElementById("result");
    board.addEventListener("click", async (event) => {{
      const button = event.target.closest("button");
      if (!button || board.dataset.done) return;
      board.dataset.done = "1";
      board.querySelectorAll("button").forEach((b) => (b.disabled = true));
      try {{
        const res = await fetch("/q/{number}/answer", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ ticket: "{ticket}", pick: Number(button.dataset.pick) }}),
        }});
        const body = await res.json();
        if (!res.ok) throw new Error(body.error || "Xato");
        result.textContent = body.correct ? "To'g'ri!" : "Noto'g'ri.";
        result.className = body.correct ? "ok" : "bad";
      }} catch (error) {{
        result.textContent = error.message;
        result.className = "bad";
      }}
    }});
  </script>
</body>
</html>
"""
