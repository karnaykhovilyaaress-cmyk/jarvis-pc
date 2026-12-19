import argparse
import re

from jarvis.brain import Brain
from jarvis.config import load_config
from jarvis.skills import load_skills
from jarvis.speak import Speaker

EXIT_WORDS = {"стоп", "выход", "выйди", "до свидания", "завершись"}


def main():
    ap = argparse.ArgumentParser(description="Джарвис — голосовой ассистент")
    ap.add_argument("--text", action="store_true",
                    help="текстовый режим без микрофона (для проверки)")
    args = ap.parse_args()

    cfg = load_config()
    speaker = Speaker(cfg)
    skills = load_skills(cfg, speaker.say)
    brain = Brain(cfg)
    wake = re.compile("|".join(re.escape(w) for w in cfg.get("wake_words", ["джарвис"])), re.I)

    listener = None
    if not args.text:
        from jarvis.listen import Listener
        listener = Listener(cfg)

    speaker.say("Джарвис запущен.")
    while True:
        try:
            text = input("Вы: ") if args.text else listener.listen()
        except (KeyboardInterrupt, EOFError):
            break
        if not text:
            continue

        m = wake.search(text)
        if args.text:
            command = text[m.end():] if m else text
        else:
            print(f"Вы: {text}")
            if not m:
                continue
            command = text[m.end():]
        command = command.strip(" ,.!?")

        if not command and listener:
            speaker.say("Слушаю.")
            command = listener.listen().strip(" ,.!?")
        if not command:
            continue
        if command.lower() in EXIT_WORDS:
            speaker.say("До свидания.")
            break

        reply = skills.handle(command) or brain.ask(command)
        speaker.say(reply)


if __name__ == "__main__":
    main()
