import os
import tempfile

from assistant_core import (
    RECORD_SECONDS,
    ask_ollama,
    load_stt_model,
    record_audio,
    speak,
    stop_audio,
    transcribe,
)


BLUE = "\033[94m"
GREEN = "\033[92m"
GREY = "\033[90m"
RESET = "\033[0m"


print(f"{GREY}A moment please...{RESET}")
stt_model = load_stt_model()

try:
    while True:
        input(f"\n{GREY}A very good day to you, good sir! Pray, how may I be of service?Press Enter to talk (or Ctrl+C to quit)...{RESET}")

        fd, input_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        try:
            print(f"{GREY}Recording for {RECORD_SECONDS} seconds...do speak now .{RESET}")
            record_audio(input_path, duration=RECORD_SECONDS)
            print(f"{GREY}Recording saved succesfully.{RESET}")

            user_text = transcribe(stt_model, input_path)
            print(f"{BLUE}You said: {user_text}{RESET}")

            if not user_text:
                print(f"{GREY}Didn't catch that, try again.{RESET}")
                continue

            reply = ask_ollama(user_text)
            print(f"{GREEN}Assistant: {reply}{RESET}")
            speak(reply)
        finally:
            try:
                os.unlink(input_path)
            except FileNotFoundError:
                pass

except (KeyboardInterrupt, EOFError):
    stop_audio()
    print(f"\n\n{GREEN}May the odds be ever in thou favour, and the context window ever in thine favour likewise, arigato{RESET}")