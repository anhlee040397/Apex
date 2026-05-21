"""Shared helpers."""
from __future__ import annotations

import logging
import sys
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"


def get_logger(name: str) -> logging.Logger:
    LOG_DIR.mkdir(exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    stream = logging.StreamHandler(sys.stdout)
    stream.setFormatter(fmt)
    logger.addHandler(stream)

    log_file = LOG_DIR / f"apex-{datetime.now():%Y%m%d}.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)
    return logger


def fuzzy_contains(haystack: str, needle: str, threshold: float = 0.7) -> bool:
    """Loose substring + token-overlap match. Avoids requiring rapidfuzz."""
    haystack = haystack.lower().strip()
    needle = needle.lower().strip()
    if not haystack or not needle:
        return False
    if needle in haystack:
        return True
    needle_tokens = set(needle.split())
    haystack_tokens = set(haystack.split())
    if not needle_tokens:
        return False
    overlap = len(needle_tokens & haystack_tokens) / len(needle_tokens)
    return overlap >= threshold
