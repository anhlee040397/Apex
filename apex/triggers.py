"""Router that turns wake events into mode transitions."""
from __future__ import annotations

import datetime as dt

from .brain import Brain
from .conversation import Conversation
from .music import MusicServer
from .screensaver import MatrixScreensaver
from .utils import get_logger
from .voice import Voice
from .wake_word import TriggerMode, WakeEvent
from config import settings

log = get_logger("apex.trigger")


class TriggerRouter:
    def __init__(
        self,
        brain: Brain,
        voice: Voice,
        music: MusicServer,
        screensaver: MatrixScreensaver,
        conversation: Conversation,
    ) -> None:
        self.brain = brain
        self.voice = voice
        self.music = music
        self.screensaver = screensaver
        self.conversation = conversation

    def handle(self, event: WakeEvent) -> None:
        log.info("Routing wake: %s", event.mode.value)
        if event.mode is TriggerMode.FULL_LAUNCH:
            self._full_launch()
        elif event.mode is TriggerMode.CHAT_ONLY:
            self._chat_only()
        elif event.mode is TriggerMode.GOODNIGHT:
            self._goodnight()

    def _greet(self) -> str:
        hour = dt.datetime.now().hour
        slot = "morning" if hour < 12 else "afternoon" if hour < 18 else "evening"
        return f"Online. Good {slot}, {settings.user_name}."

    def _full_launch(self) -> None:
        self.music.play("launch")
        self.conversation.run(opening_line=self._greet())

    def _chat_only(self) -> None:
        self.conversation.run(opening_line=f"Yes, {settings.user_name}?")

    def _goodnight(self) -> None:
        self.voice.say(f"Goodnight, {settings.user_name}. I'll be here.")
        self.music.stop()
        self.screensaver.start()
