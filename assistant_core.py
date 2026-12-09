import os
import subprocess
import sys
import tempfile
from pathlib import Path

import ollama
import sounddevice as sd
import soundfile as sf
from faster_whisper import WhisperModel


MODEL = "qwen2.5-coder:1.5b"
VOICE_FILE = "en_US-lessac-medium.onnx"
RECORD_SECONDS = 5


def load_stt_model():
    return WhisperModel("base", device="cpu", compute_type="int8")


def record_audio(path, duration=RECORD_SECONDS, samplerate=16000):
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1)
    sd.wait()
    sf.write(path, audio, samplerate)


def transcribe(model, path):
    segments, _ = model.transcribe(path)
    return " ".join(segment.text for segment in segments).strip()


def ask_ollama(prompt):
    response = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}])
    return response["message"]["content"]


def speak(text):
    voice_path = Path(__file__).resolve().parent / VOICE_FILE
    if not voice_path.is_file():
        raise FileNotFoundError(f"Missing voice file: {VOICE_FILE}")

    output_fd, output_path = tempfile.mkstemp(suffix=".wav")
    os.close(output_fd)

    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "piper",
                "--model",
                str(voice_path),
                "--output_file",
                output_path,
            ],
            input=text.encode(),
            check=True,
        )

        data, samplerate = sf.read(output_path)
        sd.play(data, samplerate)
        sd.wait()
    finally:
        try:
            os.unlink(output_path)
        except FileNotFoundError:
            pass


def stop_audio():
    sd.stop()
