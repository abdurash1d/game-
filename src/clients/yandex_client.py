"""Yandex AI Studio API client for agent communication."""
import json
import time
from typing import Dict, Any, Optional
from openai import OpenAI

from ..models.schemas import AgentRequest, CodeMakerResponse, CodeBreakerResponse


class YandexClient:
    """Client for Yandex AI Studio API integration using OpenAI client."""

    def __init__(self, api_key: str, base_url: str, timeout: int = 30, max_retries: int = 3):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.max_retries = max_retries

        # Initialize OpenAI client with Yandex AI Studio endpoint
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )

    def _make_request(self, agent_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Make request to Yandex AI Studio API using OpenAI client."""
        try:
            # Use OpenAI client to make the request
            response = self.client.chat.completions.create(
                model=agent_id,  # Yandex AI Studio uses agent_id as model identifier
                messages=[
                    {
                        "role": "user",
                        "content": json.dumps(context, ensure_ascii=False)
                    }
                ],
                temperature=0.1,  # Low temperature for consistent responses
                max_tokens=500,
                timeout=self.timeout
            )

            # Extract the assistant's message content
            if response.choices and len(response.choices) > 0:
                content = response.choices[0].message.content
                if content:
                    try:
                        return json.loads(content)
                    except json.JSONDecodeError as e:
                        raise ValueError(f"Invalid JSON response from agent: {content}") from e
                else:
                    raise ValueError("Empty response content from agent")
            else:
                raise ValueError("No choices in API response")

        except Exception as e:
            raise ConnectionError(f"Failed to communicate with Yandex AI Studio: {e}") from e

    def request_codemaker_action(self, agent_id: str, request: AgentRequest) -> CodeMakerResponse:
        """Request action from CodeMaker agent."""
        context = request.model_dump()
        raw_response = self._make_request(agent_id, context)

        try:
            response = CodeMakerResponse(**raw_response)
            return response
        except Exception as e:
            raise ValueError(f"Invalid CodeMaker response format: {raw_response}") from e

    def request_codebreaker_action(self, agent_id: str, request: AgentRequest) -> CodeBreakerResponse:
        """Request action from CodeBreaker agent."""
        context = request.model_dump()
        raw_response = self._make_request(agent_id, context)

        try:
            response = CodeBreakerResponse(**raw_response)
            return response
        except Exception as e:
            raise ValueError(f"Invalid CodeBreaker response format: {raw_response}") from e


class MockYandexClient(YandexClient):
    """Mock client for testing without real API calls."""

    def __init__(self):
        # Don't call super().__init__() to avoid API key requirement
        # Set minimal attributes for mock functionality
        self._current_round = -1
        self._mock_secret = None

    def request_codemaker_action(self, agent_id: str, request: AgentRequest) -> CodeMakerResponse:
        """Mock CodeMaker responses."""
        # Check if this is the start of a new round (no history for this round)
        current_round = getattr(self, '_current_round', -1)
        is_new_round = request.round_index != current_round or not request.history

        if is_new_round:
            # Generate new random secret for this round
            import random
            digits = list('0123456789')
            random.shuffle(digits)
            secret = ''.join(digits[:4])
            self._mock_secret = secret  # Store for consistency
            self._current_round = request.round_index  # Track current round
            return CodeMakerResponse(type="secret", secret=secret)
        else:
            # Provide feedback for current round
            from ..engine.rules import BullsCowsRules
            secret = getattr(self, '_mock_secret', "1234")  # Use stored secret or fallback
            if request.history:
                last_guess = request.history[-1]['guess']
                bulls, cows = BullsCowsRules.calculate_bulls_cows(secret, last_guess)
                return CodeMakerResponse(type="feedback", bulls=bulls, cows=cows)
            return CodeMakerResponse(type="feedback", bulls=0, cows=0)

    def request_codebreaker_action(self, agent_id: str, request: AgentRequest) -> CodeBreakerResponse:
        """Mock CodeBreaker responses."""
        # Simple strategy: try different numbers
        candidates = ["5678", "9012", "3456", "7890", "0123", "4680", "1357", "2468", "3579", "4681", "5792", "6803", "7914", "8025", "9136"]
        for candidate in candidates:
            if all(entry.get('guess') != candidate for entry in request.history):
                return CodeBreakerResponse(type="guess", guess=candidate)
        # Generate a random valid number as final fallback
        import random
        digits = list('0123456789')
        random.shuffle(digits)
        fallback = ''.join(digits[:4])
        return CodeBreakerResponse(type="guess", guess=fallback)