"""Configuration management for the Bulls and Cows application."""
import os
from typing import Optional
from dataclasses import dataclass


@dataclass
class YandexConfig:
    """Configuration for Yandex AI Studio API."""
    api_key: str
    base_url: str = "https://api.yandex.ai/studio/v1"
    timeout: int = 30
    max_retries: int = 3


@dataclass
class GameConfig:
    """Configuration for game parameters."""
    total_rounds: int = 3
    max_turns_per_round: int = 10
    codemaker_agent_id: str = ""
    codebreaker_agent_id: str = ""


@dataclass
class LoggingConfig:
    """Configuration for logging."""
    log_dir: str = "logs"
    log_level: str = "INFO"
    save_reports: bool = True


@dataclass
class AppConfig:
    """Main application configuration."""
    yandex: YandexConfig
    game: GameConfig
    logging: LoggingConfig
    use_mock_clients: bool = False


def load_config() -> AppConfig:
    """Load configuration from environment variables."""
    # Yandex AI Studio config
    api_key = os.getenv('YANDEX_API_KEY', '')
    if not api_key:
        print("Warning: YANDEX_API_KEY not set, will use mock clients")

    yandex_config = YandexConfig(
        api_key=api_key,
        base_url=os.getenv('YANDEX_BASE_URL', 'https://api.yandex.ai/studio/v1'),
        timeout=int(os.getenv('YANDEX_TIMEOUT', '30')),
        max_retries=int(os.getenv('YANDEX_MAX_RETRIES', '3'))
    )

    # Game config
    game_config = GameConfig(
        total_rounds=int(os.getenv('GAME_TOTAL_ROUNDS', '3')),
        max_turns_per_round=int(os.getenv('GAME_MAX_TURNS', '10')),
        codemaker_agent_id=os.getenv('CODEMAKER_AGENT_ID', ''),
        codebreaker_agent_id=os.getenv('CODEBREAKER_AGENT_ID', '')
    )

    # Logging config
    logging_config = LoggingConfig(
        log_dir=os.getenv('LOG_DIR', 'logs'),
        log_level=os.getenv('LOG_LEVEL', 'INFO'),
        save_reports=os.getenv('SAVE_REPORTS', 'true').lower() == 'true'
    )

    # Determine if we should use mock clients
    use_mock = not api_key or os.getenv('USE_MOCK_CLIENTS', 'false').lower() == 'true'

    return AppConfig(
        yandex=yandex_config,
        game=game_config,
        logging=logging_config,
        use_mock_clients=use_mock
    )


def validate_config(config: AppConfig) -> None:
    """Validate configuration and warn about missing required settings."""
    warnings = []

    if config.use_mock_clients:
        warnings.append("Using mock clients - set YANDEX_API_KEY for real agents")
    elif not config.yandex.api_key:
        warnings.append("YANDEX_API_KEY is required for real API calls")

    if not config.game.codemaker_agent_id:
        warnings.append("CODEMAKER_AGENT_ID not set")

    if not config.game.codebreaker_agent_id:
        warnings.append("CODEBREAKER_AGENT_ID not set")

    if config.game.total_rounds < 1:
        warnings.append("GAME_TOTAL_ROUNDS must be at least 1")

    if config.game.max_turns_per_round < 1:
        warnings.append("GAME_MAX_TURNS must be at least 1")

    for warning in warnings:
        print(f"Warning: {warning}")

    if warnings:
        print("Continuing with configuration...")