"""Game rules and validation logic for Bulls and Cows."""
import re
from typing import Tuple


class BullsCowsRules:
    """Static methods for Bulls and Cows game rules."""

    @staticmethod
    def is_valid_number(number: str) -> bool:
        """Check if a string represents a valid 4-digit number with unique digits."""
        if not isinstance(number, str):
            return False
        if len(number) != 4:
            return False
        if not re.match(r'^[0-9]{4}$', number):
            return False
        return len(set(number)) == 4

    @staticmethod
    def calculate_bulls_cows(secret: str, guess: str) -> Tuple[int, int]:
        """Calculate bulls and cows for a guess against the secret.

        Args:
            secret: The secret 4-digit number
            guess: The guessed 4-digit number

        Returns:
            Tuple of (bulls, cows) where:
            - bulls: correct digits in correct positions
            - cows: correct digits in wrong positions
        """
        if not BullsCowsRules.is_valid_number(secret) or not BullsCowsRules.is_valid_number(guess):
            raise ValueError("Both secret and guess must be valid 4-digit numbers with unique digits")

        bulls = 0
        cows = 0

        # Count bulls (correct position)
        for i in range(4):
            if guess[i] == secret[i]:
                bulls += 1

        # Count cows (correct digit, wrong position)
        secret_counts = {}
        guess_counts = {}

        for i in range(4):
            if guess[i] != secret[i]:  # Skip positions that are already bulls
                secret_counts[secret[i]] = secret_counts.get(secret[i], 0) + 1
                guess_counts[guess[i]] = guess_counts.get(guess[i], 0) + 1

        for digit in guess_counts:
            if digit in secret_counts:
                cows += min(guess_counts[digit], secret_counts[digit])

        return bulls, cows

    @staticmethod
    def generate_random_valid_number() -> str:
        """Generate a random valid 4-digit number for fallback purposes."""
        import random
        digits = list('0123456789')
        random.shuffle(digits)
        return ''.join(digits[:4])

    @staticmethod
    def validate_guess_uniqueness(guess: str, history: list) -> bool:
        """Check if guess hasn't been made before in the history."""
        return not any(entry.get('guess') == guess for entry in history)