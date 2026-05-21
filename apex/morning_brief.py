"""Morning brief — calendar + weather + priorities, read aloud at 09:00.

Stub implementation: pluggable provider functions. Wire in your real Google
Calendar / weather / WHOOP credentials inside the matching providers and the
brief composer will pick them up automatically.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Callable

import requests

from config import settings
from .brain import Brain
from .utils import get_logger
from .voice import Voice

log = get_logger("apex.brief")


@dataclass
class BriefData:
    today: dt.date
    calendar_events: list[str]
    weather_summary: str
    biometrics: dict[str, str | float | int]
    priorities: list[str]


def _fetch_calendar() -> list[str]:
    if not settings.google_calendar_credentials:
        return []
    log.info("Calendar provider not implemented yet — wire OAuth in apex/morning_brief.py.")
    return []


def _fetch_weather() -> str:
    if not settings.weather_api_key:
        return "Weather unavailable — no WEATHER_API_KEY set."
    try:
        resp = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": "London", "appid": settings.weather_api_key, "units": "metric"},
            timeout=4,
        )
        resp.raise_for_status()
        data = resp.json()
        return f"{data['weather'][0]['description']}, {data['main']['temp']:.0f}°C"
    except Exception as exc:
        log.warning("Weather fetch failed: %s", exc)
        return "Weather lookup failed."


def _fetch_biometrics() -> dict[str, str | float | int]:
    # WHOOP integration stub. Replace with a real OAuth + /v1/recovery call.
    return {}


def _fetch_priorities() -> list[str]:
    # Hook this into your task manager (Things, Todoist, Notion, etc.).
    return []


def collect_brief_data(
    calendar: Callable[[], list[str]] = _fetch_calendar,
    weather: Callable[[], str] = _fetch_weather,
    biometrics: Callable[[], dict] = _fetch_biometrics,
    priorities: Callable[[], list[str]] = _fetch_priorities,
) -> BriefData:
    return BriefData(
        today=dt.date.today(),
        calendar_events=calendar(),
        weather_summary=weather(),
        biometrics=biometrics(),
        priorities=priorities(),
    )


def speak_brief(brain: Brain, voice: Voice) -> None:
    data = collect_brief_data()
    prompt = (
        f"Deliver a morning brief for {settings.user_name} on {data.today:%A, %d %B}. "
        f"Weather: {data.weather_summary}. "
        f"Calendar: {data.calendar_events or 'no events'}. "
        f"Biometrics: {data.biometrics or 'no data'}. "
        f"Priorities: {data.priorities or 'no priorities supplied'}. "
        "Keep it under 45 seconds when spoken. Lead with the single most important thing."
    )
    voice.say(brain.respond(prompt))
