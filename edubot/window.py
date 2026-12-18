import os
import queue
import threading
from tkinter import simpledialog

import customtkinter as ctk
import speech_recognition as sr

from .answers import answer_question
from .audio import record_question, SpeechWorker


class EduBot(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("EduBot Desktop")
        self.geometry("820x650")
        self.minsize(620, 480)
        self.key = os.environ.get("GEMINI_API_KEY", "")
        self.events = queue.Queue()
        self.speech = SpeechWorker(self.events)
        self.busy = False
        self.closed = False
        # The middle row grows when the window gets bigger.
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        header = ctk.CTkFrame(self, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="EduBot", font=ctk.CTkFont(size=26, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=20, pady=(12, 0))
        ctk.CTkLabel(header, text="Your learning assistant").grid(
            row=1, column=0, sticky="w", padx=20, pady=(0, 12))
        ctk.CTkButton(header, text="Gemini key", width=105, command=self.set_key).grid(
            row=0, column=1, rowspan=2, padx=12)
        self.voice_switch = ctk.CTkSwitch(header, text="Read aloud", command=self.toggle_speech)
        self.voice_switch.grid(row=0, column=2, rowspan=2, padx=16)
        self.chat = ctk.CTkTextbox(self, wrap="word", font=ctk.CTkFont(size=15))
        self.chat.grid(row=1, column=0, sticky="nsew", padx=16, pady=12)
        self.chat.configure(state="disabled")
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 12))
        bottom.grid_columnconfigure(0, weight=1)
        self.entry = ctk.CTkEntry(bottom, placeholder_text="Ask a question or enter a command")
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 8), ipady=5)
        self.entry.bind("<Return>", lambda event: self.submit())
        self.send = ctk.CTkButton(bottom, text="Send", width=70, command=self.submit)
        self.send.grid(row=0, column=1, padx=(0, 8))
        self.mic = ctk.CTkButton(bottom, text="Speak (5s)", width=95, command=self.listen)
        self.mic.grid(row=0, column=2)
        self.status = ctk.CTkLabel(bottom, text="Ready")
        self.status.grid(row=1, column=0, sticky="w", pady=(6, 0))
        self.clear = ctk.CTkButton(bottom, text="Clear display", width=90, command=self.clear_chat)
        self.clear.grid(row=1, column=2, pady=(6, 0))
        self.add("EduBot", "Welcome! Ask Gemini a question or try /wiki planets, /data Earth, "
                 "/weather London, or /calc (12+3)*4. Each request is independent.")
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(100, self.poll)
        self.entry.focus_set()

    def add(self, who, text):
        self.chat.configure(state="normal")
        self.chat.insert("end", f"{who}\n{text}\n\n")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def clear_chat(self):
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")

    def set_key(self):
        value = simpledialog.askstring("Gemini key", "Enter your Gemini API key (kept for this session):",
                                       show="*", parent=self)
        if value is not None:
            self.key = value.strip()
            self.status.configure(text="Key set for this session" if self.key else "Key cleared")

    def toggle_speech(self):
        if self.voice_switch.get():
            self.speech.enabled.set()
        else:
            self.speech.enabled.clear()

    def set_busy(self, value, message):
        self.busy = value
        self.send.configure(state="disabled" if value else "normal")
        self.mic.configure(state="disabled" if value else "normal")
        self.status.configure(text=message)

    def submit(self, text=None):
        if self.busy:
            return
        if text is None:
            text = self.entry.get().strip()
            self.entry.delete(0, "end")
        if not text:
            return
        self.add("You", text)
        self.set_busy(True, "Working…")
        key = self.key

        # Prottyush, the slow work runs in the background so the window stays responsive.
        def work():
            try:
                result = answer_question(text, key)
                self.events.put(("answer", result))
            except (ValueError, SyntaxError, ArithmeticError) as exc:
                self.events.put(("error", str(exc)))
            except Exception as exc:
                self.events.put(("error", f"Request failed ({type(exc).__name__}). Check your connection, key and service availability."))
        threading.Thread(target=work, daemon=True).start()

    def listen(self):
        if self.busy:
            return
        self.set_busy(True, "Recording for 5 seconds, then recognizing…")

        def work():
            try:
                self.events.put(("heard", record_question()))
            except sr.UnknownValueError:
                self.events.put(("error", "Speech was unclear. Please try again."))
            except sr.RequestError:
                self.events.put(("error", "Google speech recognition is unavailable. Check your connection."))
            except Exception as exc:
                self.events.put(("error", f"Microphone recording failed ({type(exc).__name__}). Check your input device and permissions."))
        threading.Thread(target=work, daemon=True).start()

    # Only the main thread updates the window. This checks for background results.
    def poll(self):
        if self.closed:
            return
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "notice":
                    self.status.configure(text=value)
                    continue
                self.set_busy(False, "Ready")
                if kind == "heard":
                    self.submit(value)
                elif kind == "answer":
                    self.add("EduBot", value)
                    if self.speech.enabled.is_set():
                        self.speech.jobs.put(value)
                else:
                    self.add("Notice", value)
        except queue.Empty:
            pass
        self.after(100, self.poll)

    def close(self):
        self.closed = True
        self.speech.close()
        self.destroy()
