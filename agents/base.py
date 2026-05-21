"""Shared agent contract."""
from __future__ import annotations

from dataclasses import dataclass

from apex.brain import Brain


@dataclass
class Agent:
    name: str
    system_prompt: str

    def run(self, brain: Brain, prompt: str) -> str:
        previous = brain.system_prompt
        brain.system_prompt = self.system_prompt
        try:
            return brain.respond(prompt)
        finally:
            brain.system_prompt = previous
