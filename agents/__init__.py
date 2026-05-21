"""Business agent registry. Each agent is a specialist Claude persona."""
from .base import Agent
from .finance import FinanceAgent
from .sales import SalesAgent
from .ops import OpsAgent
from .content import ContentAgent
from .strategy import StrategyAgent

REGISTRY: dict[str, type[Agent]] = {
    "finance": FinanceAgent,
    "sales": SalesAgent,
    "ops": OpsAgent,
    "content": ContentAgent,
    "strategy": StrategyAgent,
}

__all__ = [
    "Agent",
    "FinanceAgent",
    "SalesAgent",
    "OpsAgent",
    "ContentAgent",
    "StrategyAgent",
    "REGISTRY",
]
