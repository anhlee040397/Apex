"""VLC music launcher with scene playlists."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from config import settings
from .utils import get_logger

log = get_logger("apex.music")

DEFAULT_PLAYLISTS: dict[str, list[str]] = {
    "launch": [],
    "focus": [],
    "shutdown": [],
}


class MusicServer:
    def __init__(self) -> None:
        self._vlc_path = settings.vlc_path or shutil.which("vlc")
        self._proc: subprocess.Popen | None = None

    @property
    def available(self) -> bool:
        return bool(self._vlc_path)

    def play(self, scene: str = "launch") -> None:
        if not self.available:
            log.info("VLC not found — set VLC_PATH in .env to enable music.")
            return
        tracks = DEFAULT_PLAYLISTS.get(scene, [])
        existing = [t for t in tracks if Path(t).exists()]
        if not existing:
            log.info("No tracks configured for scene %r — silent launch.", scene)
            return
        self.stop()
        self._proc = subprocess.Popen(
            [self._vlc_path, "--intf", "dummy", "--play-and-exit", *existing],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        log.info("Music started (%s, %d tracks).", scene, len(existing))

    def stop(self) -> None:
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        self._proc = None
