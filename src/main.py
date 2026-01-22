#!/usr/bin/env python3
"""Main entry point for Bulls and Cows AI tournament."""
import sys
import argparse
from pathlib import Path

from .config import load_config, validate_config
from .clients.yandex_client import YandexClient, MockYandexClient
from .agents.codemaker import CodeMakerAgent
from .agents.codebreaker import CodeBreakerAgent
from .engine.game_engine import GameEngine
from .logging.logger import GameLogger


def create_clients(config):
    """Create Yandex clients based on configuration."""
    if config.use_mock_clients:
        print("🔧 Using mock clients for testing")
        return MockYandexClient(), MockYandexClient()
    else:
        print("🌐 Using real Yandex AI Studio API")
        real_client = YandexClient(
            api_key=config.yandex.api_key,
            base_url=config.yandex.base_url,
            timeout=config.yandex.timeout,
            max_retries=config.yandex.max_retries
        )
        return real_client, real_client


def create_agents(config, codemaker_client, codebreaker_client):
    """Create game agents."""
    codemaker = CodeMakerAgent(
        agent_id=config.game.codemaker_agent_id,
        client=codemaker_client
    )

    codebreaker = CodeBreakerAgent(
        agent_id=config.game.codebreaker_agent_id,
        client=codebreaker_client
    )

    return codemaker, codebreaker


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description="Bulls and Cows AI Tournament",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main --rounds 5 --max-turns 8
  YANDEX_API_KEY=your_key python -m src.main --use-real-api
        """
    )

    parser.add_argument(
        '--rounds',
        type=int,
        default=None,
        help='Number of rounds to play (default: from config)'
    )

    parser.add_argument(
        '--max-turns',
        type=int,
        default=None,
        help='Maximum turns per round (default: from config)'
    )

    parser.add_argument(
        '--use-real-api',
        action='store_true',
        help='Force use of real API (ignore mock settings)'
    )

    parser.add_argument(
        '--codemaker-id',
        type=str,
        default=None,
        help='CodeMaker agent ID'
    )

    parser.add_argument(
        '--codebreaker-id',
        type=str,
        default=None,
        help='CodeBreaker agent ID'
    )

    parser.add_argument(
        '--log-dir',
        type=str,
        default=None,
        help='Directory for log files'
    )

    args = parser.parse_args()

    try:
        # Load configuration
        config = load_config()

        # Override config with command line args
        if args.rounds is not None:
            config.game.total_rounds = args.rounds
        if args.max_turns is not None:
            config.game.max_turns_per_round = args.max_turns
        if args.codemaker_id:
            config.game.codemaker_agent_id = args.codemaker_id
        if args.codebreaker_id:
            config.game.codebreaker_agent_id = args.codebreaker_id
        if args.log_dir:
            config.logging.log_dir = args.log_dir
        if args.use_real_api:
            config.use_mock_clients = False

        # Validate configuration
        validate_config(config)

        print("🎮 Bulls and Cows AI Tournament")
        print(f"   Rounds: {config.game.total_rounds}")
        print(f"   Max turns per round: {config.game.max_turns_per_round}")
        print(f"   Mock clients: {config.use_mock_clients}")
        print()

        # Create clients and agents
        codemaker_client, codebreaker_client = create_clients(config)
        codemaker_agent, codebreaker_agent = create_agents(
            config, codemaker_client, codebreaker_client
        )

        # Create logger
        logger = GameLogger(
            log_dir=config.logging.log_dir,
            log_level=getattr(__import__('logging'), config.logging.log_level.upper(), 20)
        )

        # Create and run game engine
        engine = GameEngine(
            codemaker_agent=codemaker_agent,
            codebreaker_agent=codebreaker_agent,
            total_rounds=config.game.total_rounds,
            max_turns_per_round=config.game.max_turns_per_round,
            logger=logger
        )

        # Play the game
        summary = engine.play_game()

        # Print final results
        print("\n🏁 Game completed!")
        print(f"📊 Log saved to: {logger.get_log_path()}")
        if config.logging.save_reports:
            print("📄 Summary report saved to: reports/")

        return summary

        # Exit with success
        sys.exit(0)

    except KeyboardInterrupt:
        print("\n⏹️ Game interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()