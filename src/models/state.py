"""Game state management classes."""
from typing import List, Optional
from datetime import datetime
from .schemas import GameHistoryEntry, RoundResult, GameSummary


class RoundState:
    """State of a single round."""

    def __init__(self, round_index: int, max_turns: int):
        self.round_index = round_index
        self.max_turns = max_turns
        self.turn_index = 0
        self.secret: Optional[str] = None
        self.history: List[GameHistoryEntry] = []
        self.start_time = datetime.now()
        self.invalid_attempts = 0

    def add_turn(self, guess: str, bulls: int, cows: int) -> None:
        """Add a completed turn to history."""
        entry = GameHistoryEntry(
            guess=guess,
            bulls=bulls,
            cows=cows,
            timestamp=datetime.now().isoformat()
        )
        self.history.append(entry)
        self.turn_index += 1

    def is_complete(self) -> bool:
        """Check if round is complete (win or max turns reached)."""
        if not self.history:
            return False
        last_entry = self.history[-1]
        return last_entry.bulls == 4 or self.turn_index >= self.max_turns

    def get_winner(self) -> str:
        """Get round winner: 'codebreaker' if solved, 'codemaker' if not, 'timeout' if max turns."""
        if not self.history:
            return 'timeout'

        last_entry = self.history[-1]
        if last_entry.bulls == 4:
            return 'codebreaker'
        elif self.turn_index >= self.max_turns:
            return 'timeout'
        else:
            return 'codemaker'

    def to_result(self) -> RoundResult:
        """Convert to RoundResult."""
        duration = (datetime.now() - self.start_time).total_seconds()
        return RoundResult(
            round_index=self.round_index,
            winner=self.get_winner(),
            turns_taken=self.turn_index,
            secret=self.secret or "unknown",
            invalid_attempts=self.invalid_attempts,
            duration_seconds=duration
        )


class GameState:
    """State of the entire game."""

    def __init__(self, total_rounds: int):
        self.total_rounds = total_rounds
        self.current_round_index = 0
        self.rounds: List[RoundState] = []
        self.start_time = datetime.now()

    def start_new_round(self, max_turns: int) -> RoundState:
        """Start a new round and return its state."""
        round_state = RoundState(self.current_round_index, max_turns)
        self.rounds.append(round_state)
        self.current_round_index += 1
        return round_state

    def get_current_round(self) -> Optional[RoundState]:
        """Get current round state."""
        return self.rounds[-1] if self.rounds else None

    def is_complete(self) -> bool:
        """Check if game is complete."""
        return len(self.rounds) >= self.total_rounds and all(r.is_complete() for r in self.rounds)

    def to_summary(self) -> GameSummary:
        """Convert to GameSummary."""
        round_results = [r.to_result() for r in self.rounds]

        codemaker_wins = sum(1 for r in round_results if r.winner == 'codemaker')
        codebreaker_wins = sum(1 for r in round_results if r.winner == 'codebreaker')
        timeouts = sum(1 for r in round_results if r.winner == 'timeout')

        total_turns = sum(r.turns_taken for r in round_results)
        avg_turns = total_turns / len(round_results) if round_results else 0.0

        total_invalid = sum(r.invalid_attempts for r in round_results)
        total_duration = (datetime.now() - self.start_time).total_seconds()

        return GameSummary(
            total_rounds=self.total_rounds,
            codemaker_wins=codemaker_wins,
            codebreaker_wins=codebreaker_wins,
            timeouts=timeouts,
            average_turns_per_round=avg_turns,
            total_invalid_attempts=total_invalid,
            total_duration_seconds=total_duration,
            rounds=round_results
        )