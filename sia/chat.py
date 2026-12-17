import os

from google import genai

from sia.memory import prompt_block

TEXT_MODEL = os.environ.get("GEMINI_TEXT_MODEL", "gemini-3.5-flash-lite")

SYSTEM = (
    "Sen S.I.A. (Semi-Independent Assistant) san. "
    "Muhammadning shaxsiy dasturchi yordamchisisan. "
    "Qisqa va aniq gapir. Foydalanuvchi o'zbekcha yozsa, o'zbekcha javob ber."
)


def make_client() -> genai.Client:
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY topilmadi. Uni .env fayliga yozing.")
    return genai.Client()


def _transcript(history: list[dict[str, str]]) -> str:
    lines = []
    for turn in history[-20:]:
        speaker = "Foydalanuvchi" if turn["role"] == "user" else "S.I.A."
        lines.append(f"{speaker}: {turn['content']}")
    return "\n".join(lines)


def _ask(client: genai.Client, system: str, history: list[dict[str, str]]) -> str:
    interaction = client.interactions.create(
        model=TEXT_MODEL,
        system_instruction=system,
        input=_transcript(history),
        store=False,
        timeout=45,
    )
    text = getattr(interaction, "output_text", None)
    if text and text.strip():
        return text.strip()
    raise RuntimeError("Model bo'sh javob qaytardi.")


def similar_reply(client: genai.Client, meaning: str, incoming: str) -> str:
    system = (
        "Sen Muhammadning nomidan bitta qisqa javob yozasan. "
        f"Ma'no aynan shu bo'lsin: {meaning}. "
        "So'zlarni o'zgartirishing mumkin, ma'noni emas. "
        "Yangi va'da, narx yoki sana qo'shma. Faqat yuboriladigan javobni yoz."
    )
    return _ask(client, system, [{"role": "user", "content": incoming or "..."}])


def complete(client: genai.Client, history: list[dict[str, str]]) -> str:
    return _ask(
        client,
        SYSTEM
        + prompt_block()
        + " Pastdagi suhbatning oxirgi gapiga javob ber. Tarixni qayta yozma.",
        history,
    )


def parse_office(text: str, auto: bool) -> tuple[str, str | None]:
    advice = ""
    reply = ""
    for line in text.splitlines():
        upper = line.upper()
        if upper.startswith("MASLAHAT:"):
            advice = line.split(":", 1)[1].strip()
        elif upper.startswith("JAVOB:"):
            reply = line.split(":", 1)[1].strip()
    if not advice:
        advice = text.strip()
    if not auto or not reply:
        return advice, None
    return advice, reply


def office_turn(
    client: genai.Client, history: list[dict[str, str]], auto: bool
) -> tuple[str, str | None]:
    system = (
        SYSTEM
        + prompt_block()
        + " Bu ishxona xabari. MASLAHAT faqat Muhammad uchun: nima deyilgani va nima qilish ma'qul. "
        + "JAVOB mijozga yuboriladi: qisqa, muloyim, yangi va'da to'qima. "
    )
    if auto:
        system += "Aynan shu ikki qatorni yoz:\nMASLAHAT: ...\nJAVOB: ..."
    else:
        system += "Faqat bitta qator yoz:\nMASLAHAT: ..."
    return parse_office(_ask(client, system, history), auto)
