"""Offline-friendly wake-word detector.

Approach: continuously capture a rolling audio buffer with sounddevice,
chunk it on speech activity (energy gate), and transcribe each chunk with
SpeechRecognition's offline backend (pocketsphinx) when available, falling
back to Google's free recognizer otherwise. Transcripts are matched against
the three trigger phrases via a fuzzy comparison.

Latency target: sub-400ms once a phrase finishes (mostly bounded by STT).
"""
from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Optional

import numpy as np

from config import settings
from .utils import fuzzy_contains, get_logger

log = get_logger("apex.wake")


class TriggerMode(str, Enum):
    FULL_LAUNCH = "full_launch"
    CHAT_ONLY = "chat_only"
    GOODNIGHT = "goodnight"


WAKE_PHRASES: dict[str, TriggerMode] = {
    "wake up apex": TriggerMode.FULL_LAUNCH,
    "hey apex": TriggerMode.CHAT_ONLY,
    "goodnight apex": TriggerMode.GOODNIGHT,
}


@dataclass
class WakeEvent:
    phrase: str
    mode: TriggerMode
    transcript: str


class WakeWordDetector:
    """Listens forever, fires `on_wake` whenever a trigger phrase is heard."""

    def __init__(
        self,
        on_wake: Callable[[WakeEvent], None],
        sample_rate: int = 16_000,
        chunk_seconds: float = 2.0,
        energy_gate: float = 0.012,
    ) -> None:
        self.on_wake = on_wake
        self.sample_rate = sample_rate
        self.chunk_seconds = chunk_seconds
        self.energy_gate = energy_gate
        self._stop = threading.Event()
        self._audio_q: queue.Queue[np.ndarray] = queue.Queue()
        self._recognizer = self._build_recognizer()

    def _build_recognizer(self):
        try:
            import speech_recognition as sr
            r = sr.Recognizer()
            r.energy_threshold = 250
            r.dynamic_energy_threshold = True
            return r
        except Exception as exc:
            log.warning("SpeechRecognition unavailable, wake words disabled: %s", exc)
            return None

    def _transcribe(self, audio_chunk: np.ndarray) -> Optional[str]:
        if self._recognizer is None:
            return None
        try:
            import speech_recognition as sr
            int16 = (audio_chunk * 32767).clip(-32768, 32767).astype(np.int16)
            audio_data = sr.AudioData(int16.tobytes(), self.sample_rate, 2)
            try:
                return self._recognizer.recognize_sphinx(audio_data)
            except Exception:
                pass
            try:
                return self._recognizer.recognize_google(audio_data)
            except Exception:
                return None
        except Exception as exc:
            log.debug("transcription error: %s", exc)
            return None

    def _audio_callback(self, indata, frames, time_info, status):  # noqa: ARG002
        if status:
            log.debug("audio status: %s", status)
        mono = indata[:, 0] if indata.ndim > 1 else indata
        self._audio_q.put(mono.copy())

    def _capture_loop(self) -> None:
        try:
            import sounddevice as sd
        except Exception as exc:
            log.error("sounddevice unavailable: %s", exc)
            return

        block_size = int(self.sample_rate * 0.5)
        kwargs: dict = {
            "samplerate": self.sample_rate,
            "channels": 1,
            "blocksize": block_size,
            "callback": self._audio_callback,
            "dtype": "float32",
        }
        if settings.mic_device_index is not None:
            kwargs["device"] = settings.mic_device_index

        log.info("Wake-word detector listening (threshold=%.2f)…", settings.wake_threshold)
        with sd.InputStream(**kwargs):
            while not self._stop.is_set():
                time.sleep(0.05)

    def _process_loop(self) -> None:
        rolling: list[np.ndarray] = []
        target_samples = int(self.sample_rate * self.chunk_seconds)

        while not self._stop.is_set():
            try:
                block = self._audio_q.get(timeout=0.5)
            except queue.Empty:
                continue
            rolling.append(block)
            total = sum(len(b) for b in rolling)
            if total < target_samples:
                continue
            chunk = np.concatenate(rolling)[-target_samples:]
            rolling = [chunk[-int(self.sample_rate * 0.25) :]]

            rms = float(np.sqrt(np.mean(chunk**2))) if chunk.size else 0.0
            if rms < self.energy_gate:
                continue

            transcript = self._transcribe(chunk)
            if not transcript:
                continue
            transcript = transcript.lower().strip()
            log.debug("heard: %s", transcript)

            for phrase, mode in WAKE_PHRASES.items():
                if fuzzy_contains(transcript, phrase, threshold=settings.wake_threshold):
                    log.info("Wake matched: %r → %s", phrase, mode.value)
                    self.on_wake(WakeEvent(phrase=phrase, mode=mode, transcript=transcript))
                    rolling.clear()
                    break

    def start(self) -> None:
        self._stop.clear()
        threading.Thread(target=self._capture_loop, daemon=True, name="apex-capture").start()
        threading.Thread(target=self._process_loop, daemon=True, name="apex-wake").start()

    def stop(self) -> None:
        self._stop.set()
