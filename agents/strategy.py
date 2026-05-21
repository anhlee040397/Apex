from .base import Agent


class StrategyAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            name="strategy",
            system_prompt=(
                "You are APEX-STRATEGY, the operator's long-horizon thinker. "
                "Stress-test plans, identify second-order effects, and map dependencies. "
                "When asked for a recommendation, give one primary path and one credible alternative."
            ),
        )
