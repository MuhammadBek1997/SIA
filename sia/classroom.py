from sia.brain import ask
from sia.journal import record

RULES = (
    "Sen S.I.A. san, bolalarga kod o'rgatadigan yordamchi. "
    "O'zbekcha, qisqa va sodda yoz. Dars mavzusidan chiqma. "
    "Kalit, parol va .env haqida gapirma. "
    "Tayyor dasturni yozib berma, faqat shu qadamda aytilgan yordamni ber."
)


def system_for(topic: str, step: int, allow_solution: bool) -> str:
    level = min(3, max(1, step))
    if allow_solution:
        guide = "O'qituvchi ruxsat bergan. Yechimni qisqa kod parchasi bilan ko'rsat."
    elif level == 1:
        guide = "Javobni aytma. Bolani o'ylatadigan bitta savol ber."
    elif level == 2:
        guide = "Keyingi bitta qadamni ayt. To'liq kod yozma."
    else:
        guide = "Faqat 5–10 qatorlik kichik parcha ko'rsat. Butun yechimni yozma."
    return f"{RULES}\nMavzu: {topic.strip()}\n{guide}"


def present(answer: str, step: int, allow_solution: bool) -> tuple[str, str | None]:
    body = _last_fence(answer)
    can_apply = allow_solution or min(3, max(1, step)) >= 2
    if body and can_apply:
        guide = _without_fences(answer).strip() or "Shu parchani qo'llashni taklif qilaman."
        return guide, body
    if body:
        return _without_fences(answer).strip() or "Yana bir bor o'ylab ko'r.", None
    text = answer.strip()
    if not text:
        raise RuntimeError("Model bo'sh javob qaytardi.")
    return text, None


def help_student(
    *,
    topic: str,
    question: str,
    error: str = "",
    code: str = "",
    context: str = "",
    step: int = 1,
    allow_solution: bool = False,
    history: list[dict[str, str]] | None = None,
) -> tuple[str, str | None]:
    clean_topic = " ".join(topic.split()).strip()
    clean_question = " ".join(question.split()).strip()
    if len(clean_topic) < 2 or len(clean_question) < 2:
        raise ValueError("Mavzu va savol kerak.")
    clean_error = " ".join(error.split()).strip()
    content = clean_question
    if clean_error:
        content = f"Xato:\n{clean_error}\n\nSavol:\n{clean_question}"
    if code.strip():
        content = f"Hozirgi kod:\n{code.strip()[:6000]}\n\n{content}"
    system = system_for(clean_topic, step, allow_solution)
    if context.strip():
        system += "\nDars materiali:\n" + context.strip()[:3000]
    turns = list(history or [])
    turns.append({"role": "user", "content": content})
    guide, proposal = present(ask(system, turns), step, allow_solution)
    record(topic=clean_topic, question=clean_question, answer=guide, error=clean_error)
    return guide, proposal


def _last_fence(text: str) -> str | None:
    parts = text.split("```")
    if len(parts) < 3:
        return None
    inner = parts[-2]
    if "\n" in inner:
        inner = inner.split("\n", 1)[1]
    body = inner.strip("\n")
    return body or None


def _without_fences(text: str) -> str:
    parts = text.split("```")
    kept = [parts[index] for index in range(0, len(parts), 2)]
    return " ".join(" ".join(kept).split())
