# NEP - Personal AI Assistant

A Jarvis-inspired AI assistant powered by Google Gemini, with voice support.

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
```

## Features

### Text Chat
Chat naturally with NEP powered by Google Gemini AI (free tier).

### Voice Mode
- **Speech-to-Text**: Speak and NEP understands (Google Speech Recognition)
- **Text-to-Speech**: NEP speaks back (Microsoft Edge TTS - free, high quality)
- Supports English and Persian voices
- Toggle with `/voice` command or `--voice` flag

### System Commands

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

Copy `.env.example` to `.env` and add your API key:

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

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

## Roadmap

- [x] Phase 1: CLI chat with Gemini AI
- [x] Phase 2: Voice input/output
- [ ] Phase 3: Web UI
- [ ] Phase 4: Telegram bot
- [ ] Phase 5: Desktop app
