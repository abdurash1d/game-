"""Data models and schemas for the Bulls and Cows game."""
from typing import Optional, List
from pydantic import BaseModel, Field, validator


class AgentRequest(BaseModel):
    """Request sent to an agent via Yandex AI Studio API."""

    round_index: int = Field(..., ge=0, description="Current round number (0-based)")
    turn_index: int = Field(..., ge=0, description="Current turn number (0-based)")
    max_turns: int = Field(..., gt=0, description="Maximum allowed turns per round")
    history: List[dict] = Field(default_factory=list, description="List of previous guesses and results")
    last_feedback: Optional[dict] = Field(None, description="Last feedback received (bulls/cows)")
    role: str = Field(..., pattern="^(codemaker|codebreaker)$", description="Agent's role")


class CodeMakerResponse(BaseModel):
    """Response from CodeMaker agent."""

    type: str = Field(..., pattern="^(secret|feedback)$", description="Response type")
    secret: Optional[str] = Field(None, pattern=r"^[0-9]{4}$", description="Secret number (for secret type)")
    bulls: Optional[int] = Field(None, ge=0, le=4, description="Number of bulls (for feedback type)")
    cows: Optional[int] = Field(None, ge=0, le=4, description="Number of cows (for feedback type)")
    analysis: Optional[str] = Field(None, description="Optional analysis text")

    @validator('secret')
    @classmethod
    def validate_secret(cls, v):
        """Validate secret has unique digits."""
        if v is not None and len(set(v)) != 4:
            raise ValueError('Secret must have 4 unique digits')
        return v

    @validator('bulls', 'cows')
    @classmethod
    def validate_feedback(cls, v):
        """Validate bulls/cows are provided together."""
        # This will be validated at the response level
        return v


class CodeBreakerResponse(BaseModel):
    """Response from CodeBreaker agent."""

    type: str = Field(..., pattern="^guess$", description="Response type")
    guess: str = Field(..., pattern=r"^[0-9]{4}$", description="Guessed number")
    analysis: Optional[str] = Field(None, description="Optional analysis text")

    @validator('guess')
    @classmethod
    def validate_guess(cls, v):
        """Validate guess has unique digits."""
        if len(set(v)) != 4:
            raise ValueError('Guess must have 4 unique digits')
        return v


class GameHistoryEntry(BaseModel):
    """Single entry in game history."""

    guess: str = Field(..., pattern=r"^[0-9]{4}$")
    bulls: int = Field(..., ge=0, le=4)
    cows: int = Field(..., ge=0, le=4)
    timestamp: str = Field(..., description="ISO timestamp")


class RoundResult(BaseModel):
    """Result of a single round."""

    round_index: int
    winner: str = Field(..., pattern="^(codemaker|codebreaker|timeout)$")
    turns_taken: int
    secret: str
    invalid_attempts: int = Field(default=0)
    duration_seconds: float


class GameSummary(BaseModel):
    """Summary of entire game."""

    total_rounds: int
    codemaker_wins: int
    codebreaker_wins: int
    timeouts: int
    average_turns_per_round: float
    total_invalid_attempts: int
    total_duration_seconds: float
    rounds: List[RoundResult]