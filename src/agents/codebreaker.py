"""CodeBreaker agent implementation."""
from .base import BaseAgent, InvalidAgentResponseError, AgentTimeoutError
from ..models.schemas import AgentRequest, CodeBreakerResponse
from ..clients.yandex_client import YandexClient
from ..engine.rules import BullsCowsRules


class CodeBreakerAgent(BaseAgent):
    """Agent responsible for guessing the secret number."""

    def request_action(self, request: AgentRequest) -> CodeBreakerResponse:
        """Request action from CodeBreaker agent.

        Args:
            request: Context including round/turn info and history

        Returns:
            CodeBreakerResponse with guess

        Raises:
            InvalidAgentResponseError: If agent returns invalid response
            AgentTimeoutError: If request times out
        """
        try:
            response = self.client.request_codebreaker_action(self.agent_id, request)

            # Validate guess uniqueness
            if not BullsCowsRules.validate_guess_uniqueness(response.guess, request.history):
                raise InvalidAgentResponseError(f"CodeBreaker repeated previous guess: {response.guess}")

            # Validate guess format
            if not BullsCowsRules.is_valid_number(response.guess):
                raise InvalidAgentResponseError(f"CodeBreaker provided invalid guess: {response.guess}")

            return response

        except ConnectionError as e:
            raise AgentTimeoutError(f"CodeBreaker agent timeout: {e}") from e
        except ValueError as e:
            raise InvalidAgentResponseError(f"Invalid CodeBreaker response: {e}") from e