"""Terminal Matrix screensaver. Triggered by 'Goodnight APEX'."""
from __future__ import annotations

import random
import shutil
import sys
import threading
import time

from .utils import get_logger

log = get_logger("apex.screensaver")

GLYPHS = "ｦｧｨｩｪｫｬｭｮｯｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜ0123456789"


class MatrixScreensaver:
    def __init__(self) -> None:
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def _run(self) -> None:
        cols, rows = shutil.get_terminal_size((80, 24))
        drops = [random.randint(-rows, 0) for _ in range(cols)]
        sys.stdout.write("\033[?25l\033[2J")  # hide cursor, clear
        try:
            while not self._stop.is_set():
                lines = []
                for i, depth in enumerate(drops):
                    if 0 <= depth < rows:
                        glyph = random.choice(GLYPHS)
                        lines.append(f"\033[{depth + 1};{i + 1}H\033[32m{glyph}")
                    drops[i] = depth + 1 if depth < rows + random.randint(0, 6) else random.randint(-rows, 0)
                sys.stdout.write("".join(lines))
                sys.stdout.flush()
                time.sleep(0.06)
        finally:
            sys.stdout.write("\033[0m\033[2J\033[H\033[?25h")
            sys.stdout.flush()

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True, name="apex-matrix")
        self._thread.start()
        log.info("Screensaver engaged.")

    def stop(self) -> None:
        self._stop.set()
