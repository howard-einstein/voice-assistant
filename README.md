# voice-assistant

An offline voice assistant and part of a larger personal "JARVIS" assistant project. It records five seconds from the microphone, transcribes the audio, sends the text to a local LLM, and speaks the reply aloud. It is designed to be fully open source, subscription-free, and usable without API keys; it works offline once its models are downloaded and runs on a CPU-only laptop with 16 GB of RAM. Expect a few seconds of latency per reply on CPU.

## Pipeline

```text
Microphone (sounddevice)
  -> faster-whisper (base, CPU, int8)
  -> Ollama (qwen2.5-coder:1.5b)
  -> Piper TTS (en_US-lessac-medium)
  -> Speakers
```

## Requirements

- Python 3.12 in a virtual environment
- CPU-only laptop; tested with 16 GB of RAM and no GPU
- Ollama with the `qwen2.5-coder:1.5b` model
- Project dependencies from `requirements.txt`

Tested on CachyOS (Arch Linux), GNOME, and the fish shell. The project was originally built on Windows.

## Setup

1. Clone the repository and enter its directory:

   ```bash
   git clone <repository-url>
   cd voice-assistant
   ```

2. Create and activate a virtual environment inside the project folder:

   ```bash
   python3.12 -m venv venv
   ```

   Bash or zsh:

   ```bash
   source venv/bin/activate
   ```

   fish:

   ```fish
   source venv/bin/activate.fish
   ```

3. Install the Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Install and start Ollama, then download the model:

   ```bash
   sudo pacman -S ollama
   sudo systemctl enable --now ollama
   ollama pull qwen2.5-coder:1.5b
   ```

5. Download the Piper voice into the project folder. The `.onnx` and `.onnx.json` files are gitignored, so download them on each new machine:

   ```bash
   python -m piper.download_voices en_US-lessac-medium
   ```

6. Start the assistant:

   ```bash
   python assistant_loop.py
   ```

## Usage

Press Enter to record and process five seconds of audio. Press Ctrl+C to quit; the assistant stops any audio playback and prints a goodbye message.

## Project files

- `assistant_loop.py`: main program
- `mic_utils.py`: microphone selection and volume boost helpers
- `download_voice.py`: downloads the Piper voice files
- `test_stt.py`, `test_mic.py`, `test_wakeword.py`, `list_devices.py`: small test scripts
- `requirements.txt`: pinned dependencies

## Troubleshooting

- `metadata_errors` TypeError from faster-whisper: the `av` package is too new. Run `pip install --only-binary=:all: "av<16"`.
- `ConnectionError` from Ollama: the service is not running. Start it with `sudo systemctl enable --now ollama`.
- `Unable to find voice`: Piper voice files are missing from the project folder. Run the download command in step 5.
- The fish prompt does not show `(venv)`: this is cosmetic. Check the active Python with `which python`.

## Roadmap

- [x] Text to speech (Piper)
- [x] Speech to text (faster-whisper)
- [x] Full pipeline loop with local LLM
- [ ] Continuous listening without pressing Enter
- [ ] Wake word ("hey jarvis") with openWakeWord
- [ ] Conversation memory
- [ ] Command routing and system control
