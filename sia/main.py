from dotenv import load_dotenv

from sia.chat import complete, make_client


def main() -> None:
    load_dotenv()
    client = make_client()
    history: list[dict[str, str]] = []
    print("S.I.A. tayyor. Chiqish uchun exit yozing.")
    while True:
        try:
            user_text = input("\nSiz: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user_text:
            continue
        if user_text.lower() in {"exit", "quit", "chiq"}:
            break
        history.append({"role": "user", "content": user_text})
        answer = complete(client, history)
        history.append({"role": "assistant", "content": answer})
        print(f"\nS.I.A.: {answer}")


if __name__ == "__main__":
    main()
