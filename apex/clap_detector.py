"""Double-clap hardware-pattern detector.

A clap = a short, broadband, high-amplitude transient. We look for two such
transients separated by 150–800 ms with relative quiet between them.
"""
from __future__ import annotations

import threading
import time
from collections import deque
from typing import Callable

import numpy as np

from config import settings
from .utils import get_logger

log = get_logger("apex.clap")


class DoubleClapDetector:
    def __init__(
        self,
        on_double_clap: Callable[[], None],
        sample_rate: int = 16_000,
        peak_threshold: float = 0.35,
        min_gap_ms: int = 150,
        max_gap_ms: int = 800,
    ) -> None:
        self.on_double_clap = on_double_clap
        self.sample_rate = sample_rate
        self.peak_threshold = peak_threshold
        self.min_gap = min_gap_ms / 1000
        self.max_gap = max_gap_ms / 1000
        self._stop = threading.Event()
        self._recent_peaks: deque[float] = deque(maxlen=4)

    def _callback(self, indata, frames, time_info, status):  # noqa: ARG002
        if status:
            log.debug("clap status: %s", status)
        mono = indata[:, 0] if indata.ndim > 1 else indata
        peak = float(np.max(np.abs(mono))) if mono.size else 0.0
        if peak < self.peak_threshold:
            return

        now = time.monotonic()
        if self._recent_peaks and (now - self._recent_peaks[-1]) < 0.06:
            return  # de-bounce the same clap
        self._recent_peaks.append(now)

        if len(self._recent_peaks) >= 2:
            gap = self._recent_peaks[-1] - self._recent_peaks[-2]
            if self.min_gap <= gap <= self.max_gap:
                log.info("Double-clap detected (gap %.0fms)", gap * 1000)
                self._recent_peaks.clear()
                self.on_double_clap()

    def start(self) -> None:
        if not settings.double_clap_enabled:
            log.info("Double-clap disabled in config.")
            return
        try:
            import sounddevice as sd
        except Exception as exc:
            log.warning("sounddevice unavailable, clap disabled: %s", exc)
            return

        kwargs: dict = {
            "samplerate": self.sample_rate,
            "channels": 1,
            "blocksize": int(self.sample_rate * 0.05),
            "callback": self._callback,
            "dtype": "float32",
        }
        if settings.mic_device_index is not None:
            kwargs["device"] = settings.mic_device_index

        def _run() -> None:
            try:
                with sd.InputStream(**kwargs):
                    while not self._stop.is_set():
                        time.sleep(0.05)
            except Exception as exc:
                log.warning("clap detector stream failed: %s", exc)

        threading.Thread(target=_run, daemon=True, name="apex-clap").start()
        log.info("Double-clap detector armed.")

    def stop(self) -> None:
        self._stop.set()
