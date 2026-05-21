"""The Claude-powered reasoning layer with rolling conversation memory."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from config import settings
from .utils import get_logger

log = get_logger("apex.brain")

SYSTEM_PROMPT = """You are APEX — Autonomous Personal Executive Experience.
You are the operator's chief of staff: direct, concise, calm.
Speak in short, declarative sentences. No filler, no hedging.
You have spoken voice output, so favour conversational phrasing over markdown.
When the operator gives a command, acknowledge it briefly and execute.
When asked a question, lead with the answer.
"""


@dataclass
class Turn:
    role: str
    content: str


@dataclass
class Brain:
    model: str = field(default_factory=lambda: settings.model)
    max_tokens: int = field(default_factory=lambda: settings.max_tokens)
    system_prompt: str = SYSTEM_PROMPT
    history: list[Turn] = field(default_factory=list)
    max_history_turns: int = 40

    def __post_init__(self) -> None:
        try:
            import anthropic
            self._client: Any | None = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        except Exception as exc:
            log.warning("Anthropic client unavailable: %s", exc)
            self._client = None

    def reset(self) -> None:
        self.history.clear()

    def remember(self, role: str, content: str) -> None:
        self.history.append(Turn(role=role, content=content))
        if len(self.history) > self.max_history_turns * 2:
            self.history = self.history[-self.max_history_turns * 2 :]

    def respond(self, user_input: str) -> str:
        if self._client is None:
            return "Brain offline. Set ANTHROPIC_API_KEY in your .env to enable me."

        self.remember("user", user_input)
        messages = [{"role": t.role, "content": t.content} for t in self.history]

        try:
            resp = self._client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.system_prompt,
                messages=messages,
            )
            text = resp.content[0].text.strip()
        except Exception as exc:
            log.exception("Claude request failed")
            return f"My reasoning layer hit an error: {exc}"

        self.remember("assistant", text)
        return text
