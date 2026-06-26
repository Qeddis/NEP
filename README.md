# NEP - Personal AI Assistant

A Jarvis-inspired AI assistant powered by Google Gemini, with voice support and Telegram bot.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set your API key (free from https://aistudio.google.com/apikey)
export GEMINI_API_KEY='your-key-here'

# Run NEP (text mode)
python main.py

# Run NEP (voice mode)
python main.py --voice

# Run NEP Telegram Bot
export TELEGRAM_TOKEN='your-bot-token'
python bot.py
```

## Features

### Text Chat (CLI)
Chat naturally with NEP powered by Google Gemini AI (free tier).

### Voice Mode (CLI)
- **Speech-to-Text**: Speak and NEP understands (Google Speech Recognition)
- **Text-to-Speech**: NEP speaks back (Microsoft Edge TTS - free, high quality)
- Supports English and Persian voices
- Toggle with `/voice` command or `--voice` flag

### Telegram Bot
- Chat with NEP from Telegram
- Send voice messages — NEP transcribes and responds
- Get voice replies (toggle with `/voice`)
- Per-user conversation memory
- Commands: `/start`, `/help`, `/clear`, `/voice`, `/search`

### System Commands (CLI)

| Command | Description |
|---------|-------------|
| `/search <query>` | Search the web |
| `/open <url>` | Open a website |
| `/shell <cmd>` | Run a shell command |
| `/app <name>` | Open an application |
| `/voice` | Toggle voice mode |
| `/clear` | Clear conversation history |
| `/help` | Show available commands |
| `exit` / `quit` | Exit NEP |

## Configuration

Copy `.env.example` to `.env` and add your keys:

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY and TELEGRAM_TOKEN
```

### Getting a Telegram Bot Token

1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Choose a name (e.g. "NEP Assistant")
4. Choose a username (e.g. "nep_ai_bot")
5. Copy the token and add to `.env`

### Voice Dependencies

For full voice support on your system:

**macOS:**
```bash
brew install portaudio
pip install pyaudio
```

**Ubuntu/Debian:**
```bash
sudo apt-get install portaudio19-dev python3-pyaudio ffmpeg
pip install pyaudio
```

**Windows:**
```bash
pip install pyaudio
```

> Note: Text-to-Speech (edge-tts) works everywhere without extra setup.
> Speech-to-Text requires PyAudio + a microphone.
> For Telegram voice messages, `ffmpeg` is needed on the server.

## Roadmap

- [x] Phase 1: CLI chat with Gemini AI
- [x] Phase 2: Voice input/output
- [x] Phase 3: Telegram bot
- [ ] Phase 4: Web UI
- [ ] Phase 5: Desktop app
