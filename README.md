# NEP - Telegram AI Assistant

A Jarvis-inspired personal AI assistant for Telegram, powered by Google Gemini.

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your keys to .env
python bot.py
```

## Setup

### 1. Gemini API Key (free)
- Go to https://aistudio.google.com/apikey
- Create an API key
- Add to `.env`

### 2. Telegram Bot Token
1. Open Telegram, search `@BotFather`
2. Send `/newbot`
3. Choose a name (e.g. "NEP Assistant")
4. Choose a username (e.g. `nep_ai_bot`)
5. Copy the token → add to `.env`

### 3. Run
```bash
python bot.py
```

## Features

- 💬 Chat with Gemini AI from Telegram
- 🎤 Send voice messages — NEP transcribes and responds
- 🔊 Voice replies (`/voice` to toggle)
- 🧠 Per-user conversation memory
- 🌐 Auto-detects Persian/English for voice

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Start the bot |
| `/help` | Show help |
| `/clear` | Clear conversation memory |
| `/voice` | Toggle voice responses on/off |
| `/search <query>` | Get a search link |

## Server Requirements

- Python 3.10+
- `ffmpeg` (for voice message transcription)

Install ffmpeg:
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg
```

## Deploy

NEP runs as a long-running process. On a server:
```bash
# Using screen
screen -S nep
python bot.py

# Or with systemd, Docker, etc.
```
