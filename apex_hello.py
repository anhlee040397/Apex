"""APEX Quick Start — your first win.

Run with:  python apex_hello.py

Confirms the brain (Claude) and the voice (ElevenLabs) are wired up.
Falls back to pyttsx3 if ElevenLabs is unreachable so you still hear
something.
"""
from __future__ import annotations

import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import anthropic

YOUR_NAME = os.getenv("APEX_NAME", "Operator")
MODEL = os.getenv("APEX_MODEL", "claude-sonnet-4-6")
VOICE = os.getenv("APEX_VOICE", "Adam")


def _speak(text: str) -> None:
    """Try ElevenLabs first, fall back to pyttsx3."""
    try:
        from elevenlabs.client import ElevenLabs
        from elevenlabs import play
        voice = ElevenLabs()
        audio = voice.generate(text=text, voice=VOICE)
        play(audio)
        return
    except Exception as exc:
        print(f"[apex] ElevenLabs unavailable ({exc}); using offline voice.")

    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except Exception as exc:
        print(f"[apex] No voice backend available: {exc}")


def main() -> int:
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY not set. Copy .env.example to .env and fill it in.")
        return 1

    brain = anthropic.Anthropic()
    response = brain.messages.create(
        model=MODEL,
        max_tokens=80,
        messages=[
            {
                "role": "user",
                "content": f"Say a short, direct greeting to {YOUR_NAME}. One sentence.",
            }
        ],
    )
    text = response.content[0].text.strip()
    print(f"APEX: {text}")
    _speak(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
