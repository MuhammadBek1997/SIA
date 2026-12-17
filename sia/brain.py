import json
import os
import urllib.error
import urllib.request

from google import genai

TEXT_MODEL = os.environ.get("GEMINI_TEXT_MODEL", "gemini-3.5-flash-lite")
_gemini: genai.Client | None = None


def ask(system: str, history: list[dict[str, str]]) -> str:
    kind = os.environ.get("SIA_BRAIN", "gemini").strip().lower()
    if kind == "openai":
        return _ask_openai(system, history)
    if kind != "gemini":
        raise RuntimeError("SIA_BRAIN gemini yoki openai bo'lishi kerak.")
    return _ask_gemini(system, history)


def _transcript(history: list[dict[str, str]]) -> str:
    lines = []
    for turn in history[-20:]:
        role = turn.get("role")
        speaker = "O'quvchi" if role == "user" else "S.I.A."
        lines.append(f"{speaker}: {turn.get('content', '')}")
    return "\n".join(lines)


def _gemini_client() -> genai.Client:
    global _gemini
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY topilmadi. Uni .env fayliga yozing.")
    if _gemini is None:
        _gemini = genai.Client()
    return _gemini


def _ask_gemini(system: str, history: list[dict[str, str]]) -> str:
    try:
        return _gemini_once(system, history)
    except Exception as error:
        if "closed" not in str(error).lower():
            raise
        global _gemini
        _gemini = None
        return _gemini_once(system, history)


def _gemini_once(system: str, history: list[dict[str, str]]) -> str:
    interaction = _gemini_client().interactions.create(
        model=TEXT_MODEL,
        system_instruction=system,
        input=_transcript(history),
        store=False,
        timeout=45,
    )
    text = getattr(interaction, "output_text", None)
    if text and str(text).strip():
        return str(text).strip()
    raise RuntimeError("Model bo'sh javob qaytardi.")


def _ask_openai(system: str, history: list[dict[str, str]]) -> str:
    base = os.environ.get("SIA_BRAIN_BASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SIA_BRAIN_API_KEY", "").strip()
    model = os.environ.get("SIA_BRAIN_MODEL", "").strip()
    if not base or not key or not model:
        raise RuntimeError(
            "Ochiq model uchun SIA_BRAIN_BASE_URL, SIA_BRAIN_API_KEY va SIA_BRAIN_MODEL kerak."
        )
    messages = [{"role": "system", "content": system}]
    for turn in history[-20:]:
        role = "assistant" if turn.get("role") == "assistant" else "user"
        messages.append({"role": role, "content": turn.get("content", "")})
    payload = json.dumps(
        {"model": model, "messages": messages, "temperature": 0.3}
    ).encode("utf-8")
    request = urllib.request.Request(
        f"{base}/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"Model so'rovi rad etildi: {error.code}. {detail}") from error
    except urllib.error.URLError as error:
        raise RuntimeError("Model serveriga ulanib bo'lmadi.") from error
    try:
        text = body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError("Model javobining shakli noma'lum.") from error
    if not str(text).strip():
        raise RuntimeError("Model bo'sh javob qaytardi.")
    return str(text).strip()
