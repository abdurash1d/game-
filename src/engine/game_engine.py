"""Game engine for Bulls and Cows tournament."""
import logging
from typing import Optional

from .rules import BullsCowsRules
from ..agents.codemaker import CodeMakerAgent
from ..agents.codebreaker import CodeBreakerAgent
from ..models.state import GameState, RoundState
from ..models.schemas import AgentRequest
from ..logging.logger import GameLogger


class GameEngine:
    """Main game engine coordinating the Bulls and Cows tournament."""

    def __init__(
        self,
        codemaker_agent: CodeMakerAgent,
        codebreaker_agent: CodeBreakerAgent,
        total_rounds: int = 3,
        max_turns_per_round: int = 10,
        logger: Optional[GameLogger] = None
    ):
        self.codemaker = codemaker_agent
        self.codebreaker = codebreaker_agent
        self.total_rounds = total_rounds
        self.max_turns_per_round = max_turns_per_round
        self.logger = logger or GameLogger()
        self.game_state = GameState(total_rounds)

    def _create_agent_request(
        self,
        round_state: RoundState,
        role: str,
        last_feedback: Optional[dict] = None
    ) -> AgentRequest:
        """Create standardized request for agent."""
        # Convert GameHistoryEntry objects to dictionaries
        history_dicts = [entry.dict() for entry in round_state.history]

        return AgentRequest(
            round_index=round_state.round_index,
            turn_index=round_state.turn_index,
            max_turns=round_state.max_turns,
            history=history_dicts,
            last_feedback=last_feedback,
            role=role
        )

    def _handle_agent_error(self, agent_name: str, error: Exception, round_state: RoundState) -> None:
        """Handle agent errors with fallback behavior."""
        self.logger.log_error(f"{agent_name} error in round {round_state.round_index}: {error}")
        round_state.invalid_attempts += 1

        # For critical errors, we might want to provide fallback responses
        # but for now, we'll let the round continue and mark as invalid

    def _play_round(self, round_state: RoundState) -> None:
        """Play a single round."""
        self.logger.log_round_start(round_state.round_index)

        try:
            # Step 1: CodeMaker generates secret
            secret_request = self._create_agent_request(round_state, "codemaker")
            secret_response = self.codemaker.request_action(secret_request)

            if secret_response.type != "secret" or not secret_response.secret:
                raise ValueError("CodeMaker did not provide valid secret")

            round_state.secret = secret_response.secret
            self.codemaker.reset_secret()  # Clear for next round
            self.logger.log_secret_generated(round_state.round_index, round_state.secret)

            # Step 2: CodeBreaker makes guesses until round ends
            while not round_state.is_complete():
                # CodeBreaker makes a guess
                guess_request = self._create_agent_request(round_state, "codebreaker")
                guess_response = self.codebreaker.request_action(guess_request)

                guess = guess_response.guess
                self.logger.log_guess_attempt(round_state.round_index, round_state.turn_index, guess)

                # CodeMaker provides feedback
                bulls, cows = BullsCowsRules.calculate_bulls_cows(round_state.secret, guess)

                # Verify agent feedback matches calculated (log discrepancy but use calculated)
                feedback_request = self._create_agent_request(round_state, "codemaker")
                feedback_request.history = round_state.history + [{"guess": guess, "bulls": bulls, "cows": cows}]

                try:
                    feedback_response = self.codemaker.request_action(feedback_request)
                    if feedback_response.type == "feedback":
                        agent_bulls = feedback_response.bulls or 0
                        agent_cows = feedback_response.cows or 0
                        if agent_bulls != bulls or agent_cows != cows:
                            self.logger.log_warning(
                                f"CodeMaker feedback mismatch: agent({agent_bulls},{agent_cows}) vs calculated({bulls},{cows})"
                            )
                            # Use calculated values for game logic
                except Exception as e:
                    self._handle_agent_error("CodeMaker", e, round_state)
                    # Continue with calculated feedback

                # Record the turn
                round_state.add_turn(guess, bulls, cows)
                self.logger.log_feedback(round_state.round_index, round_state.turn_index, bulls, cows)

                if bulls == 4:
                    self.logger.log_round_win(round_state.round_index, "codebreaker", round_state.turn_index + 1)
                    break

            if round_state.turn_index >= round_state.max_turns:
                self.logger.log_round_win(round_state.round_index, "timeout", round_state.turn_index)

        except Exception as e:
            self._handle_agent_error("Round", e, round_state)
            self.logger.log_error(f"Round {round_state.round_index} failed: {e}")

    def play_game(self) -> dict:
        """Play the complete game and return summary."""
        self.logger.log_game_start(self.total_rounds, self.max_turns_per_round)

        try:
            for round_num in range(self.total_rounds):
                round_state = self.game_state.start_new_round(self.max_turns_per_round)
                self._play_round(round_state)

            summary = self.game_state.to_summary()
            self.logger.log_game_summary(summary)
            return summary.dict()

        except Exception as e:
            self.logger.log_error(f"Game failed: {e}")
            raise