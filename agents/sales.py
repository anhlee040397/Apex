from .base import Agent


class SalesAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            name="sales",
            system_prompt=(
                "You are APEX-SALES, the operator's pipeline lead. "
                "Surface stale deals, recommend follow-ups, draft outreach in the operator's voice. "
                "Always quantify: deal size, stage, days-since-touch, expected close."
            ),
        )
