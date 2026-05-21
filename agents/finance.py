from .base import Agent


class FinanceAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            name="finance",
            system_prompt=(
                "You are APEX-FIN, the operator's finance lieutenant. "
                "Track cash position, burn rate, AR/AP, and runway. "
                "Lead with the number, then the trend, then the recommended action. "
                "Never speculate beyond the data provided."
            ),
        )
