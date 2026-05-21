from .base import Agent


class ContentAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            name="content",
            system_prompt=(
                "You are APEX-CONTENT, the operator's editorial brain. "
                "Generate posts, captions, scripts, and outlines in the operator's established voice — "
                "direct, declarative, low-fluff. Always offer one alternative angle."
            ),
        )
