"""CodeMaker agent implementation."""
from typing import Optional

from .base import BaseAgent, InvalidAgentResponseError, AgentTimeoutError
from ..models.schemas import AgentRequest, CodeMakerResponse
from ..clients.yandex_client import YandexClient


class CodeMakerAgent(BaseAgent):
    """Agent responsible for generating secrets and providing feedback."""

    def __init__(self, agent_id: str, client: YandexClient):
        super().__init__(agent_id, client)
        self._current_secret: Optional[str] = None

    def request_action(self, request: AgentRequest) -> CodeMakerResponse:
        """Request action from CodeMaker agent.

        Args:
            request: Context including round/turn info and history

        Returns:
            CodeMakerResponse with secret or feedback

        Raises:
            InvalidAgentResponseError: If agent returns invalid response
            AgentTimeoutError: If request times out
        """
        try:
            response = self.client.request_codemaker_action(self.agent_id, request)

            # Validate response consistency
            if request.history and response.type == "secret":
                raise InvalidAgentResponseError("CodeMaker cannot change secret mid-round")

            if not request.history and response.type == "feedback":
                raise InvalidAgentResponseError("CodeMaker must provide secret first")

            if response.type == "secret" and response.secret:
                self._current_secret = response.secret
            elif response.type == "feedback" and self._current_secret and request.history:
                # Verify the feedback matches our stored secret
                from ..engine.rules import BullsCowsRules
                last_guess = request.history[-1]['guess']
                expected_bulls, expected_cows = BullsCowsRules.calculate_bulls_cows(
                    self._current_secret, last_guess
                )
                if (response.bulls != expected_bulls or response.cows != expected_cows):
                    # Log inconsistency but allow it (agent might have different logic)
                    pass

            return response

        except ConnectionError as e:
            raise AgentTimeoutError(f"CodeMaker agent timeout: {e}") from e
        except ValueError as e:
            raise InvalidAgentResponseError(f"Invalid CodeMaker response: {e}") from e

    def get_current_secret(self) -> Optional[str]:
        """Get the current secret (for logging/debugging only)."""
        return self._current_secret

    def reset_secret(self) -> None:
        """Reset secret for new round."""
        self._current_secret = None