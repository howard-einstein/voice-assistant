import sounddevice as sd
import soundfile as sf
import subprocess
import ollama
from faster_whisper import WhisperModel

BLUE = "\033[94m"
GREEN = "\033[92m"
GREY = "\033[90m"
RESET = "\033[0m"

# Load STT model once (slow to load, fast to reuse)
print(f"{GREY}A moment please...{RESET}")
stt_model = WhisperModel("base", device="cpu", compute_type="int8")

def record_audio(filename="input.wav", duration=5, samplerate=16000):
    print(f"{GREY}Recording for {duration} seconds...do speak now .{RESET}")
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1)
    sd.wait()
    sf.write(filename, audio, samplerate)
    print(f"{GREY}Recording saved succesfully.{RESET}")

def transcribe(filename="input.wav"):
    segments, _ = stt_model.transcribe(filename)
    text = " ".join(segment.text for segment in segments).strip()
    return text

def ask_ollama(prompt, model="qwen2.5-coder:1.5b"):
    response = ollama.chat(model=model, messages=[
        {"role": "user", "content": prompt}
    ])
    return response["message"]["content"]

def speak(text, output_file="response.wav"):
    subprocess.run(
        ["python", "-m", "piper",
         "--model", "en_US-lessac-medium.onnx",
         "--output_file", output_file],
        input=text.encode(),
    )
    # Play it back
    data, samplerate = sf.read(output_file)
    sd.play(data, samplerate)
    sd.wait()

# Main loop
try:
    while True:
        input(f"\n{GREY}A very good day to you, good sir! Pray, how may I be of service?Press Enter to talk (or Ctrl+C to quit)...{RESET}")
        record_audio()
        user_text = transcribe()
        print(f"{BLUE}You said: {user_text}{RESET}")

        if not user_text:
            print(f"{GREY}Didn't catch that, try again.{RESET}")
            continue

        reply = ask_ollama(user_text)
        print(f"{GREEN}Assistant: {reply}{RESET}")

        speak(reply)

except (KeyboardInterrupt, EOFError):
    sd.stop()  
    print(f"\n\n{GREEN}May the odds be ever in thou favour, and the context window ever in thine favour likewise, arigato{RESET}")