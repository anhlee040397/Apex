"""Central configuration loaded from environment variables."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent


def _bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _int(value: str | None, default: int | None = None) -> int | None:
    if value is None or value.strip() == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _float(value: str | None, default: float) -> float:
    if value is None or value.strip() == "":
        return default
    try:
        return float(value)
    except ValueError:
        return default


@dataclass
class Settings:
    anthropic_api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    elevenlabs_api_key: str = field(default_factory=lambda: os.getenv("ELEVENLABS_API_KEY", ""))

    model: str = field(default_factory=lambda: os.getenv("APEX_MODEL", "claude-sonnet-4-6"))
    voice: str = field(default_factory=lambda: os.getenv("APEX_VOICE", "Adam"))
    user_name: str = field(default_factory=lambda: os.getenv("APEX_NAME", "Operator"))
    max_tokens: int = field(default_factory=lambda: _int(os.getenv("APEX_MAX_TOKENS"), 400) or 400)

    wake_threshold: float = field(default_factory=lambda: _float(os.getenv("APEX_WAKE_THRESHOLD"), 0.55))
    mic_device_index: int | None = field(default_factory=lambda: _int(os.getenv("APEX_MIC_DEVICE_INDEX")))
    double_clap_enabled: bool = field(default_factory=lambda: _bool(os.getenv("APEX_DOUBLE_CLAP_ENABLED"), True))

    vlc_path: str = field(default_factory=lambda: os.getenv("VLC_PATH", ""))
    weather_api_key: str = field(default_factory=lambda: os.getenv("WEATHER_API_KEY", ""))
    google_calendar_credentials: str = field(default_factory=lambda: os.getenv("GOOGLE_CALENDAR_CREDENTIALS", ""))

    sample_rate: int = 16_000
    chunk_seconds: float = 2.0

    def validate(self) -> list[str]:
        problems: list[str] = []
        if not self.anthropic_api_key:
            problems.append("ANTHROPIC_API_KEY is missing — Claude brain disabled.")
        if not self.elevenlabs_api_key:
            problems.append("ELEVENLABS_API_KEY is missing — falling back to pyttsx3.")
        return problems


settings = Settings()
