# Bulls and Cows AI Tournament

A terminal-based Python application where two AI agents (CodeMaker and CodeBreaker) play the classic Bulls and Cows game against each other using Yandex AI Studio API.

## 🎮 Game Rules

- **Objective**: Guess a 4-digit secret number with unique digits
- **Feedback**:
  - **Bull** (🐂): Correct digit in correct position
  - **Cow** (🐄): Correct digit in wrong position
- **Win Condition**: CodeBreaker guesses the number in ≤10 turns, or CodeMaker wins by default

## 🏗️ Architecture

```
src/
├── main.py                 # CLI entry point
├── config.py               # Configuration management
├── engine/
│   ├── game_engine.py      # Game orchestration
│   └── rules.py            # Validation & game logic
├── agents/
│   ├── base.py             # Abstract agent interface
│   ├── codemaker.py        # Secret generator & feedback provider
│   └── codebreaker.py      # Number guesser
├── clients/
│   └── yandex_client.py    # Yandex AI Studio API client (OpenAI-compatible)
├── models/
│   ├── schemas.py          # Pydantic data models
│   └── state.py            # Game state management
├── logging/
│   └── logger.py           # Structured logging
└── utils/
    └── serialization.py    # JSON utilities
```

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Yandex AI Studio account with API access

### Installation

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd bulls-cows-ai
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   export YANDEX_API_KEY="your-api-key-here"
   export CODEMAKER_AGENT_ID="your-codemaker-agent-id"
   export CODEBREAKER_AGENT_ID="your-codebreaker-agent-id"
   ```

3. **Run the game**:
   ```bash
   python -m src.main
   ```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `YANDEX_API_KEY` | - | Yandex AI Studio API key |
| `YANDEX_BASE_URL` | `https://api.yandex.ai/studio/v1` | API base URL |
| `YANDEX_TIMEOUT` | `30` | Request timeout (seconds) |
| `YANDEX_MAX_RETRIES` | `3` | Max retry attempts |
| `GAME_TOTAL_ROUNDS` | `3` | Number of rounds per game |
| `GAME_MAX_TURNS` | `10` | Max turns per round |
| `CODEMAKER_AGENT_ID` | - | CodeMaker agent identifier |
| `CODEBREAKER_AGENT_ID` | - | CodeBreaker agent identifier |
| `LOG_DIR` | `logs` | Directory for log files |
| `LOG_LEVEL` | `INFO` | Logging level |
| `USE_MOCK_CLIENTS` | `false` | Use mock clients for testing |

### Command Line Options

```bash
python -m src.main [OPTIONS]

Options:
  --rounds INT              Number of rounds to play
  --max-turns INT           Maximum turns per round
  --use-real-api            Force real API usage
  --codemaker-id STR        CodeMaker agent ID
  --codebreaker-id STR      CodeBreaker agent ID
  --log-dir STR             Log directory path
  --help                    Show help message
```

## 🤖 Yandex AI Studio Setup

### 1. Create Agents

Create two agents in Yandex AI Studio:

1. **CodeMaker Agent**: Generates secrets and provides feedback
2. **CodeBreaker Agent**: Makes strategic guesses

### 2. Configure System Prompts

Use the provided prompts from `prompts/` directory:

- `codemaker_prompt.md` - For the CodeMaker agent
- `codebreaker_prompt.md` - For the CodeBreaker agent

### 3. JSON Schema Configuration

Ensure agents return responses matching these schemas:

**CodeMaker Response**:
```json
{
  "type": "secret" | "feedback",
  "secret": "1234",     // For secret type
  "bulls": 2,           // For feedback type
  "cows": 1,            // For feedback type
  "analysis": "..."     // Optional
}
```

**CodeBreaker Response**:
```json
{
  "type": "guess",
  "guess": "5678",
  "analysis": "..."     // Optional
}
```

## 📊 Logging & Reports

### Log Files
- **Game logs**: `logs/game_YYYYMMDD_HHMMSS.txt`
- **Detailed summaries**: `reports/summary_YYYYMMDD_HHMMSS.md`

### Log Format
```
2024-01-20 10:30:15 - INFO - 🎮 Game started: 3 rounds, max 10 turns per round
2024-01-20 10:30:15 - INFO - 📍 Round 1 started
2024-01-20 10:30:16 - INFO - 🔐 Round 1: Secret generated (****)
2024-01-20 10:30:17 - INFO - 🎯 Round 1, Turn 1: Guess = 1234
2024-01-20 10:30:18 - INFO - 📊 Round 1, Turn 1: 1 bulls, 2 cows
...
```

## 🧪 Testing

### Mock Mode
Run without API keys for testing:
```bash
python -m src.main  # Automatically uses mock clients
```

### Unit Tests
```bash
pytest tests/
```

## 📈 Example Output

```
🎮 Bulls and Cows AI Tournament
   Rounds: 3
   Max turns per round: 10
   Mock clients: false

🎮 Game started: 3 rounds, max 10 turns per round
📍 Round 1 started
🔐 Round 1: Secret generated (****)
🎯 Round 1, Turn 1: Guess = 1234
📊 Round 1, Turn 1: 1 bulls, 2 cows
🎯 Round 1, Turn 2: Guess = 1567
📊 Round 1, Turn 2: 2 bulls, 1 cows
🎯 Round 1, Turn 3: Guess = 1658
📊 Round 1, Turn 3: 3 bulls, 1 cows
🎯 Round 1, Turn 4: Guess = 1659
🏆 Round 1 won by CodeBreaker in 4 turns!

📋 Game Summary:
   Total rounds: 3
   CodeBreaker wins: 2
   CodeMaker wins: 1
   Timeouts: 0
   Average turns per round: 6.33
   Total invalid attempts: 0
   Total duration: 45.67 seconds
```

## 🛠️ Development

### Code Quality
```bash
# Format code
black src/
isort src/

# Type checking
mypy src/

# Linting
flake8 src/
```

### Project Structure
- **Clean Architecture**: Separation of concerns with clear boundaries
- **Type Hints**: Full type annotation for better IDE support
- **Error Handling**: Comprehensive error handling with graceful degradation
- **Testing**: Mock clients enable thorough testing without API calls

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋 Support

For questions or issues:
1. Check the logs in `logs/` directory
2. Review configuration settings
3. Test with mock clients first
4. Check Yandex AI Studio agent configurations


When environment variables for Yandex AI Studio are not provided,
the system automatically switches to mock agents.
This allows full local testing without external dependencies.
