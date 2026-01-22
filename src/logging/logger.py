"""Logging utilities for the Bulls and Cows game."""
import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..models.schemas import GameSummary


class GameLogger:
    """Custom logger for Bulls and Cows game events."""

    def __init__(self, log_dir: str = "logs", log_level: int = logging.INFO):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        # Create timestamped log file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = self.log_dir / f"game_{timestamp}.txt"

        # Configure logger
        self.logger = logging.getLogger("bulls_cows")
        self.logger.setLevel(log_level)

        # Remove any existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)

        # File handler
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(log_level)

        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)

        self.logger.addHandler(file_handler)

        # Also log to console for user feedback
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def log_game_start(self, total_rounds: int, max_turns: int) -> None:
        """Log game initialization."""
        self.logger.info(f"🎮 Game started: {total_rounds} rounds, max {max_turns} turns per round")

    def log_round_start(self, round_index: int) -> None:
        """Log round start."""
        self.logger.info(f"📍 Round {round_index + 1} started")

    def log_secret_generated(self, round_index: int, secret: str) -> None:
        """Log secret generation."""
        self.logger.info(f"🔐 Round {round_index + 1}: Secret = {secret}")

    def log_guess_attempt(self, round_index: int, turn_index: int, guess: str) -> None:
        """Log a guess attempt."""
        self.logger.info(f"🎯 Round {round_index + 1}, Turn {turn_index + 1}: Guess = {guess}")

    def log_feedback(self, round_index: int, turn_index: int, bulls: int, cows: int) -> None:
        """Log feedback provided."""
        self.logger.info(f"📊 Round {round_index + 1}, Turn {turn_index + 1}: {bulls} bulls, {cows} cows")

    def log_round_win(self, round_index: int, winner: str, turns_taken: Optional[int] = None) -> None:
        """Log round completion."""
        if winner == "codebreaker":
            self.logger.info(f"🏆 Round {round_index + 1} won by CodeBreaker in {turns_taken} turns!")
        elif winner == "timeout":
            self.logger.info(f"⏰ Round {round_index + 1} ended in timeout after {turns_taken} turns")
        else:
            self.logger.info(f"🛡️ Round {round_index + 1} won by CodeMaker (secret not found)")

    def log_game_summary(self, summary: GameSummary) -> None:
        """Log complete game summary."""
        self.logger.info("📋 Game Summary:")
        self.logger.info(f"   Total rounds: {summary.total_rounds}")
        self.logger.info(f"   CodeBreaker wins: {summary.codebreaker_wins}")
        self.logger.info(f"   CodeMaker wins: {summary.codemaker_wins}")
        self.logger.info(f"   Timeouts: {summary.timeouts}")
        self.logger.info(".2f")
        self.logger.info(f"   Total invalid attempts: {summary.total_invalid_attempts}")
        self.logger.info(".2f")

        # Save detailed summary to reports
        self._save_summary_report(summary)

    def log_error(self, message: str) -> None:
        """Log an error."""
        self.logger.error(f"❌ {message}")

    def log_warning(self, message: str) -> None:
        """Log a warning."""
        self.logger.warning(f"⚠️ {message}")

    def _save_summary_report(self, summary: GameSummary) -> None:
        """Save detailed summary to reports directory."""
        reports_dir = Path("reports")
        reports_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = reports_dir / f"summary_{timestamp}.md"

        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("# Bulls and Cows Game Summary\n\n")
            f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("## Overall Statistics\n")
            f.write(f"- Total rounds: {summary.total_rounds}\n")
            f.write(f"- CodeBreaker wins: {summary.codebreaker_wins}\n")
            f.write(f"- CodeMaker wins: {summary.codemaker_wins}\n")
            f.write(f"- Timeouts: {summary.timeouts}\n")
            f.write(f"- Average turns per round: {summary.average_turns_per_round:.2f}\n")
            f.write(f"- Total invalid attempts: {summary.total_invalid_attempts}\n")
            f.write(f"- Total duration: {summary.total_duration_seconds:.2f} seconds\n\n")

            f.write("## Round Details\n")
            for round_result in summary.rounds:
                f.write(f"### Round {round_result.round_index + 1}\n")
                f.write(f"- Winner: {round_result.winner}\n")
                f.write(f"- Turns taken: {round_result.turns_taken}\n")
                f.write(f"- Secret: {round_result.secret}\n")
                f.write(f"- Invalid attempts: {round_result.invalid_attempts}\n")
                f.write(f"- Duration: {round_result.duration_seconds:.2f} seconds\n\n")

        self.logger.info(f"📄 Detailed summary saved to {report_file}")

    def get_log_path(self) -> Path:
        """Get the path to the current log file."""
        return self.log_file