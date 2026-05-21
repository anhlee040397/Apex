"""Two-layer voice pipeline. ElevenLabs primary, pyttsx3 fallback."""
from __future__ import annotations

from typing import Any

from config import settings
from .utils import get_logger

log = get_logger("apex.voice")


class Voice:
    def __init__(self) -> None:
        self._eleven: Any | None = None
        self._offline: Any | None = None

        if settings.elevenlabs_api_key:
            try:
                from elevenlabs.client import ElevenLabs
                self._eleven = ElevenLabs(api_key=settings.elevenlabs_api_key)
                log.info("ElevenLabs voice ready (%s).", settings.voice)
            except Exception as exc:
                log.warning("ElevenLabs init failed: %s", exc)

        try:
            import pyttsx3
            self._offline = pyttsx3.init()
            self._offline.setProperty("rate", 185)
        except Exception as exc:
            log.warning("pyttsx3 init failed: %s", exc)

    def say(self, text: str) -> None:
        if not text:
            return
        log.info("APEX → %s", text)

        if self._eleven is not None:
            try:
                from elevenlabs import play
                audio = self._eleven.generate(text=text, voice=settings.voice)
                play(audio)
                return
            except Exception as exc:
                log.warning("ElevenLabs playback failed, falling back: %s", exc)

        if self._offline is not None:
            try:
                self._offline.say(text)
                self._offline.runAndWait()
                return
            except Exception as exc:
                log.warning("pyttsx3 playback failed: %s", exc)

        print(f"[voice unavailable] APEX: {text}")
