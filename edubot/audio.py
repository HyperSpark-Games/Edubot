import ctypes
import os
import queue
import threading

import numpy as np
import sounddevice as sd
import speech_recognition as sr


def record_question():
    # Prottyush, I use the microphone's default sample rate so the device can record reliably.
    device = sd.query_devices(kind="input")
    rate = int(device["default_samplerate"])
    # This records five seconds of 16-bit audio. We wait until recording finishes.
    recording = sd.rec(int(5 * rate), samplerate=rate, channels=1, dtype="int16")
    sd.wait()
    # SpeechRecognition can read these bytes without opening the microphone itself.
    audio = sr.AudioData(np.ascontiguousarray(recording).tobytes(), rate, 2)
    recognizer = sr.Recognizer()
    recognizer.operation_timeout = 15
    return recognizer.recognize_google(audio)


class SpeechWorker:
    def __init__(self, events):
        # I use a queue to send speech jobs to one background thread.
        self.events = events
        self.jobs = queue.Queue()
        self.enabled = threading.Event()
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        com = None
        engine = None
        if os.name == "nt":
            com = ctypes.windll.ole32
            com.CoInitialize(None)
        try:
            while True:
                text = self.jobs.get()
                if text is None:
                    return
                if not self.enabled.is_set():
                    continue
                try:
                    # Keeping the speech engine on this thread helps Windows speech work correctly.
                    if engine is None:
                        import pyttsx3
                        engine = pyttsx3.init()
                    engine.say(text[:1200])
                    engine.runAndWait()
                except Exception:
                    self.events.put(("notice", "Text-to-speech could not start. Check your Windows speech voices."))
                    engine = None
        finally:
            if engine is not None:
                engine.stop()
            if com is not None:
                com.CoUninitialize()

    def close(self):
        self.enabled.clear()
        self.jobs.put(None)
