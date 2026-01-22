"""Base agent class for Bulls and Cows game."""
from abc import ABC, abstractmethod
from typing import Union

from ..models.schemas import AgentRequest, CodeMakerResponse, CodeBreakerResponse
from ..clients.yandex_client import YandexClient


class BaseAgent(ABC):
    """Abstract base class for game agents."""

    def __init__(self, agent_id: str, client: YandexClient):
        self.agent_id = agent_id
        self.client = client

    @abstractmethod
    def request_action(self, request: AgentRequest) -> Union[CodeMakerResponse, CodeBreakerResponse]:
        """Request an action from the agent.

        Args:
            request: The context for the agent

        Returns:
            Agent's response according to their role
        """
        pass


class AgentError(Exception):
    """Base exception for agent-related errors."""
    pass


class InvalidAgentResponseError(AgentError):
    """Raised when agent returns invalid response."""
    pass


class AgentTimeoutError(AgentError):
    """Raised when agent request times out."""
    pass