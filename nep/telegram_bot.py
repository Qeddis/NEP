"""NEP Telegram Bot - Chat with NEP through Telegram."""

import asyncio
import logging
import os
import tempfile
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from .config import GEMINI_API_KEY, MODEL_NAME, NEP_SYSTEM_PROMPT, DATA_DIR
from .commands import get_time, search_web

logger = logging.getLogger(__name__)

# Telegram bot token
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")

# Per-user memory storage
TELEGRAM_DATA_DIR = DATA_DIR / "telegram"
TELEGRAM_DATA_DIR.mkdir(parents=True, exist_ok=True)


class TelegramNEP:
    """NEP instance for a single Telegram user."""

    def __init__(self, user_id: int):
        self.user_id = user_id
        self._client = None
        self._chat = None
        self._history_file = TELEGRAM_DATA_DIR / f"{user_id}.json"
        self._messages: list[dict] = []
        self._max_context = 20
        self._load_history()

    def _load_history(self) -> None:
        """Load user's chat history."""
        import json

        if self._history_file.exists():
            try:
                with open(self._history_file) as f:
                    self._messages = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._messages = []

    def _save_history(self) -> None:
        """Save user's chat history."""
        import json

        try:
            with open(self._history_file, "w") as f:
                json.dump(self._messages, f, ensure_ascii=False, indent=2)
        except IOError:
            pass

    def _get_context(self) -> list:
        """Get recent messages in google-genai format."""
        from google.genai import types

        recent = self._messages[-self._max_context:]
        return [
            types.Content(role=m["role"], parts=[types.Part(text=m["content"])])
            for m in recent
        ]

    def initialize(self) -> bool:
        """Initialize Gemini client for this user."""
        if not GEMINI_API_KEY:
            return False
        try:
            from google import genai

            self._client = genai.Client(api_key=GEMINI_API_KEY)
            history = self._get_context() if self._messages else None
            self._chat = self._client.chats.create(
                model=MODEL_NAME,
                config=genai.types.GenerateContentConfig(
                    system_instruction=NEP_SYSTEM_PROMPT,
                ),
                history=history,
            )
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Gemini for user {self.user_id}: {e}")
            return False

    def chat(self, message: str) -> str:
        """Send a message and get NEP's response."""
        from datetime import datetime

        # Handle built-in commands
        lower = message.lower().strip()
        if lower in ("time", "/time", "what time is it"):
            return f"Current time: {get_time()}"
        if lower.startswith("/search "):
            query = message[8:].strip()
            return search_web(query)

        try:
            self._messages.append({
                "role": "user",
                "content": message,
                "timestamp": datetime.now().isoformat(),
            })
            response = self._chat.send_message(message)
            reply = response.text.strip()
            self._messages.append({
                "role": "model",
                "content": reply,
                "timestamp": datetime.now().isoformat(),
            })
            # Trim old messages
            if len(self._messages) > self._max_context * 2:
                self._messages = self._messages[-self._max_context * 2:]
            self._save_history()
            return reply
        except Exception as e:
            return f"Sorry Boss, I hit an error: {e}"

    def clear(self) -> None:
        """Clear conversation history."""
        from google import genai

        self._messages = []
        self._save_history()
        self._chat = self._client.chats.create(
            model=MODEL_NAME,
            config=genai.types.GenerateContentConfig(
                system_instruction=NEP_SYSTEM_PROMPT,
            ),
        )


# Global user sessions store
_user_sessions: dict[int, TelegramNEP] = {}


def _get_user_nep(user_id: int) -> TelegramNEP:
    """Get or create a NEP instance for a user."""
    if user_id not in _user_sessions:
        nep = TelegramNEP(user_id)
        if not nep.initialize():
            raise RuntimeError("Failed to initialize NEP (check GEMINI_API_KEY)")
        _user_sessions[user_id] = nep
    return _user_sessions[user_id]


# --- Command Handlers ---


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    user = update.effective_user
    welcome = (
        f"Hey {user.first_name}! I'm NEP, your personal AI assistant.\n\n"
        "I'm here to help you with anything — just send me a message "
        "or a voice note and I'll respond.\n\n"
        "Commands:\n"
        "/help - Show available commands\n"
        "/clear - Clear conversation history\n"
        "/voice - Get response as voice message\n\n"
        "Let's get started, Boss! 🤖"
    )
    await update.message.reply_text(welcome)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    help_text = (
        "🤖 *NEP Commands:*\n\n"
        "/start - Start fresh\n"
        "/help - This help message\n"
        "/clear - Clear conversation memory\n"
        "/voice - Toggle voice responses\n"
        "/search <query> - Web search\n\n"
        "*Tips:*\n"
        "• Send text messages to chat\n"
        "• Send voice messages — I'll transcribe and respond\n"
        "• Reply with /voice to get my response as audio too"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /clear command."""
    user_id = update.effective_user.id
    try:
        nep = _get_user_nep(user_id)
        nep.clear()
        await update.message.reply_text("Memory cleared. Fresh start, Boss! 🧹")
    except RuntimeError as e:
        await update.message.reply_text(f"Error: {e}")


async def cmd_voice_toggle(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /voice command - toggle voice responses."""
    voice_enabled = context.user_data.get("voice_response", False)
    context.user_data["voice_response"] = not voice_enabled
    state = "ON 🔊" if not voice_enabled else "OFF 🔇"
    await update.message.reply_text(f"Voice responses: {state}")


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming text messages."""
    user_id = update.effective_user.id
    text = update.message.text

    try:
        nep = _get_user_nep(user_id)
    except RuntimeError as e:
        await update.message.reply_text(f"⚠️ {e}")
        return

    # Show typing action
    await update.message.chat.send_action("typing")

    reply = nep.chat(text)

    # Send as voice if enabled
    voice_enabled = context.user_data.get("voice_response", False)
    if voice_enabled:
        await _send_voice_reply(update, reply)
    else:
        # Split long messages (Telegram limit is 4096 chars)
        if len(reply) > 4000:
            parts = [reply[i:i + 4000] for i in range(0, len(reply), 4000)]
            for part in parts:
                await update.message.reply_text(part)
        else:
            await update.message.reply_text(reply)


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming voice messages."""
    user_id = update.effective_user.id

    try:
        nep = _get_user_nep(user_id)
    except RuntimeError as e:
        await update.message.reply_text(f"⚠️ {e}")
        return

    await update.message.chat.send_action("typing")

    # Download voice file
    voice = update.message.voice or update.message.audio
    if not voice:
        await update.message.reply_text("Couldn't process that audio, Boss.")
        return

    try:
        file = await voice.get_file()
        # Download to temp file
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
            tmp_path = tmp.name
        await file.download_to_drive(tmp_path)

        # Transcribe using speech recognition
        transcribed = await _transcribe_voice(tmp_path)

        if not transcribed:
            await update.message.reply_text(
                "Couldn't understand that voice message. Try again? 🎤"
            )
            return

        # Show what was heard
        await update.message.reply_text(f"🎤 _\"{transcribed}\"_", parse_mode="Markdown")
        await update.message.chat.send_action("typing")

        # Get NEP response
        reply = nep.chat(transcribed)

        # Always reply with voice for voice input
        await _send_voice_reply(update, reply)

    except Exception as e:
        logger.error(f"Voice processing error: {e}")
        await update.message.reply_text("Had trouble with that voice message, Boss.")
    finally:
        # Cleanup temp file
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


async def _transcribe_voice(file_path: str) -> str | None:
    """Transcribe an OGG voice file to text."""
    import subprocess

    # Convert OGG to WAV using ffmpeg
    wav_path = file_path.replace(".ogg", ".wav")
    try:
        subprocess.run(
            ["ffmpeg", "-i", file_path, "-ar", "16000", "-ac", "1", wav_path],
            capture_output=True,
            timeout=30,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None

    if not Path(wav_path).exists():
        return None

    # Transcribe with SpeechRecognition
    try:
        import speech_recognition as sr

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio = recognizer.record(source)
        # Try Persian first, then English
        try:
            text = recognizer.recognize_google(audio, language="fa-IR")
        except sr.UnknownValueError:
            text = recognizer.recognize_google(audio, language="en-US")
        return text
    except Exception:
        return None
    finally:
        try:
            os.unlink(wav_path)
        except OSError:
            pass


async def _send_voice_reply(update: Update, text: str) -> None:
    """Send a text reply as both text and voice message."""
    # Send text first
    if len(text) > 4000:
        parts = [text[i:i + 4000] for i in range(0, len(text), 4000)]
        for part in parts:
            await update.message.reply_text(part)
    else:
        await update.message.reply_text(text)

    # Generate voice
    try:
        import edge_tts

        # Detect language for voice selection
        is_persian = any("\u0600" <= c <= "\u06FF" for c in text)
        voice = "fa-IR-FaridNeural" if is_persian else "en-US-GuyNeural"

        # Limit TTS to 500 chars
        tts_text = text[:500] if len(text) > 500 else text

        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp_path = tmp.name

        communicate = edge_tts.Communicate(tts_text, voice)
        await communicate.save(tmp_path)

        # Send voice note
        with open(tmp_path, "rb") as audio_file:
            await update.message.reply_voice(audio_file)

    except Exception as e:
        logger.debug(f"Voice reply failed: {e}")
    finally:
        try:
            os.unlink(tmp_path)
        except (OSError, UnboundLocalError):
            pass


def run_bot() -> None:
    """Start the Telegram bot."""
    if not TELEGRAM_TOKEN:
        print("Error: TELEGRAM_TOKEN not set!")
        print("Get one from @BotFather on Telegram and add to .env")
        return

    if not GEMINI_API_KEY:
        print("Error: GEMINI_API_KEY not set!")
        print("Get one from https://aistudio.google.com/apikey")
        return

    print(f"🤖 NEP Telegram Bot starting...")
    print(f"Press Ctrl+C to stop.\n")

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Register handlers
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(CommandHandler("voice", cmd_voice_toggle))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, handle_voice))

    # Start polling
    app.run_polling(allowed_updates=Update.ALL_TYPES)
