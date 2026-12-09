import os
import tempfile
import threading

import customtkinter as ctk

from assistant_core import (
    RECORD_SECONDS,
    ask_ollama,
    load_stt_model,
    record_audio,
    speak,
    stop_audio,
    transcribe,
)


class JarvisApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("JARVIS")
        self.geometry("700x520")
        self.minsize(700, 520)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.model = None
        self.closing = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=0, sticky="nsew", padx=18, pady=18)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(0, weight=1)

        self.chat = ctk.CTkTextbox(main, wrap="word", font=("TkDefaultFont", 14))
        self.chat.grid(row=0, column=0, sticky="nsew", padx=0, pady=(0, 12))
        self.chat.tag_config("blue", foreground="#60a5fa")
        self.chat.tag_config("green", foreground="#4ade80")
        self.chat.tag_config("grey", foreground="#9ca3af")

        controls = ctk.CTkFrame(main, fg_color="transparent")
        controls.grid(row=1, column=0, sticky="ew")
        controls.grid_columnconfigure(0, weight=1)

        self.status_label = ctk.CTkLabel(
            controls,
            text="Loading",
            anchor="w",
            font=("TkDefaultFont", 14, "bold"),
        )
        self.status_label.grid(row=0, column=0, sticky="w", padx=(2, 10))

        self.talk_button = ctk.CTkButton(
            controls,
            text="Talk",
            height=48,
            width=180,
            font=("TkDefaultFont", 16, "bold"),
            command=self.start_talk,
            state="disabled",
        )
        self.talk_button.grid(row=0, column=1, padx=(0, 8))

        self.stop_button = ctk.CTkButton(
            controls,
            text="Stop",
            height=48,
            width=100,
            fg_color="#b91c1c",
            hover_color="#991b1b",
            font=("TkDefaultFont", 16, "bold"),
            command=stop_audio,
        )
        self.stop_button.grid(row=0, column=2)

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.add_chat("Loading Whisper model...", "grey")

        # Model loading cannot run on the UI thread because it can take several seconds.
        threading.Thread(target=self.load_model_worker, daemon=True).start()

    def schedule_update(self, callback):
        if not self.closing:
            self.after(0, callback)

    def set_status(self, status):
        self.status_label.configure(text=status)

    def add_chat(self, text, color="grey"):
        self.chat.configure(state="normal")
        self.chat.insert("end", text + "\n", (color,))
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def load_model_worker(self):
        try:
            model = load_stt_model()
            self.model = model

            def ready():
                self.set_status("Idle")
                self.add_chat("Ready", "grey")
                self.talk_button.configure(state="normal")

            self.schedule_update(ready)

        except Exception as exc:
            def failed():
                self.set_status("Error")
                self.add_chat(self.readable_error(exc), "grey")

            self.schedule_update(failed)

    def start_talk(self):
        if self.model is None:
            return

        self.talk_button.configure(state="disabled")
        threading.Thread(target=self.talk_worker, daemon=True).start()

    def talk_worker(self):
        fd, input_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)

        try:
            self.schedule_update(lambda: self.set_status("Listening"))
            self.schedule_update(lambda: self.add_chat("Recording for 5 seconds...", "grey"))
            record_audio(input_path, duration=RECORD_SECONDS)

            user_text = transcribe(self.model, input_path)
            if not user_text:
                self.schedule_update(lambda: self.add_chat("Didn't catch that", "grey"))
                self.schedule_update(lambda: self.set_status("Idle"))
                self.schedule_update(lambda: self.talk_button.configure(state="normal"))
                return

            self.schedule_update(lambda: self.add_chat(f"You said: {user_text}", "blue"))
            self.schedule_update(lambda: self.set_status("Thinking"))

            reply = ask_ollama(user_text)
            self.schedule_update(lambda: self.add_chat(f"Assistant: {reply}", "green"))

            self.schedule_update(lambda: self.set_status("Speaking"))
            speak(reply)
            self.schedule_update(lambda: self.set_status("Idle"))
            self.schedule_update(lambda: self.talk_button.configure(state="normal"))

        except Exception as exc:
            message = self.readable_error(exc)
            self.schedule_update(lambda: self.set_status("Error"))
            self.schedule_update(lambda: self.add_chat(message, "grey"))
            self.schedule_update(lambda: self.talk_button.configure(state="normal"))
        finally:
            try:
                os.unlink(input_path)
            except FileNotFoundError:
                pass

    def readable_error(self, exc):
        message = str(exc).strip().replace("\n", " ")
        if not message:
            message = exc.__class__.__name__
        if len(message) > 180:
            message = message[:177] + "..."
        return f"Error: {message}"

    def on_close(self):
        if self.closing:
            return
        self.closing = True
        stop_audio()
        self.destroy()


if __name__ == "__main__":
    app = JarvisApp()
    app.mainloop()
