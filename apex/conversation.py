"""The interactive voice <-> brain loop."""
from __future__ import annotations

import threading
from typing import Optional

from .brain import Brain
from .utils import get_logger
from .voice import Voice

log = get_logger("apex.conversation")


class Conversation:
    """Handles one back-and-forth session until the operator says 'stop' / 'goodbye'."""

    EXIT_PHRASES = {"stop", "goodbye", "that's all", "thats all", "exit apex"}

    def __init__(self, brain: Brain, voice: Voice) -> None:
        self.brain = brain
        self.voice = voice
        self._active = threading.Event()

    @property
    def active(self) -> bool:
        return self._active.is_set()

    def _listen_once(self, timeout: float = 8.0) -> Optional[str]:
        try:
            import speech_recognition as sr
        except Exception:
            log.warning("SpeechRecognition missing — falling back to typed input.")
            try:
                return input("you> ").strip()
            except EOFError:
                return None

        r = sr.Recognizer()
        r.dynamic_energy_threshold = True
        try:
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.3)
                audio = r.listen(source, timeout=timeout, phrase_time_limit=15)
            try:
                return r.recognize_sphinx(audio)
            except Exception:
                return r.recognize_google(audio)
        except Exception as exc:
            log.debug("listen failed: %s", exc)
            return None

    def run(self, opening_line: str | None = None) -> None:
        self._active.set()
        if opening_line:
            self.voice.say(opening_line)

        while self._active.is_set():
            heard = self._listen_once()
            if not heard:
                self.voice.say("Still here. Say the word when you need me.")
                break
            heard = heard.strip()
            log.info("operator: %s", heard)
            if heard.lower() in self.EXIT_PHRASES:
                self.voice.say("Standing down.")
                break
            reply = self.brain.respond(heard)
            self.voice.say(reply)

        self._active.clear()

    def stop(self) -> None:
        self._active.clear()
