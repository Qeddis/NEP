# NEP - Personal AI Assistant

A Jarvis-inspired AI assistant powered by Google Gemini.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set your API key (free from https://aistudio.google.com/apikey)
export GEMINI_API_KEY='your-key-here'

# Run NEP
python main.py
```

## Commands

| Command | Description |
|---------|-------------|
| `/search <query>` | Search the web |
| `/open <url>` | Open a website |
| `/shell <cmd>` | Run a shell command |
| `/app <name>` | Open an application |
| `/clear` | Clear conversation history |
| `/help` | Show available commands |
| `exit` / `quit` | Exit NEP |

Or just type naturally to chat!

## Configuration

Copy `.env.example` to `.env` and add your API key:

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

## Roadmap

- [x] Phase 1: CLI chat with Gemini AI
- [ ] Phase 2: Voice input/output
- [ ] Phase 3: Web UI
- [ ] Phase 4: Telegram bot
- [ ] Phase 5: Desktop app
