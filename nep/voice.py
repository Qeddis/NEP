"""NEP voice module - Speech-to-Text and Text-to-Speech."""

import asyncio
import io
import tempfile
import wave
from pathlib import Path

try:
    import speech_recognition as sr

    STT_AVAILABLE = True
except ImportError:
    STT_AVAILABLE = False

try:
    import edge_tts

    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

try:
    import pyaudio  # noqa: F401 - needed by speech_recognition for mic

    MIC_AVAILABLE = True
except (ImportError, OSError):
    MIC_AVAILABLE = False

try:
    from pydub import AudioSegment
    from pydub.playback import play as pydub_play

    PLAYBACK_AVAILABLE = True
except ImportError:
    PLAYBACK_AVAILABLE = False


# Default TTS voice (Microsoft Edge voices)
# Persian: "fa-IR-DilaraNeural" (female), "fa-IR-FaridNeural" (male)
# English: "en-US-GuyNeural" (male), "en-US-JennyNeural" (female)
DEFAULT_VOICE = "en-US-GuyNeural"
PERSIAN_VOICE = "fa-IR-FaridNeural"


def get_voice_status() -> dict:
    """Check which voice features are available."""
    return {
        "stt": STT_AVAILABLE and MIC_AVAILABLE,
        "tts": TTS_AVAILABLE,
        "playback": PLAYBACK_AVAILABLE,
        "details": {
            "speech_recognition": STT_AVAILABLE,
            "microphone": MIC_AVAILABLE,
            "edge_tts": TTS_AVAILABLE,
            "pydub_playback": PLAYBACK_AVAILABLE,
        },
    }


def listen(timeout: int = 5, phrase_limit: int = 15, language: str = "en-US") -> str | None:
    """Listen to microphone and convert speech to text.

    Args:
        timeout: Max seconds to wait for speech to start.
        phrase_limit: Max seconds of speech to capture.
        language: Language code for recognition.

    Returns:
        Recognized text or None if failed.
    """
    if not STT_AVAILABLE:
        return None
    if not MIC_AVAILABLE:
        return None

    recognizer = sr.Recognizer()
    recognizer.dynamic_energy_threshold = True

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)

        # Use Google's free speech recognition
        text = recognizer.recognize_google(audio, language=language)
        return text
    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        return None
    except Exception:
        return None


async def speak(text: str, voice: str | None = None, output_file: str | None = None) -> str | None:
    """Convert text to speech using Edge TTS.

    Args:
        text: Text to speak.
        voice: TTS voice name (defaults based on text language).
        output_file: Optional path to save audio file.

    Returns:
        Path to audio file, or None if failed.
    """
    if not TTS_AVAILABLE:
        return None

    if voice is None:
        # Auto-detect: if text has Persian/Arabic characters, use Persian voice
        if any("\u0600" <= c <= "\u06FF" for c in text):
            voice = PERSIAN_VOICE
        else:
            voice = DEFAULT_VOICE

    if output_file is None:
        output_file = tempfile.mktemp(suffix=".mp3")

    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_file)
        return output_file
    except Exception:
        return None


async def speak_and_play(text: str, voice: str | None = None) -> bool:
    """Speak text and play it through speakers.

    Args:
        text: Text to speak.
        voice: TTS voice name.

    Returns:
        True if successfully played, False otherwise.
    """
    audio_file = await speak(text, voice)
    if not audio_file:
        return False

    if PLAYBACK_AVAILABLE:
        try:
            audio = AudioSegment.from_mp3(audio_file)
            pydub_play(audio)
            return True
        except Exception:
            pass

    # Fallback: try system player
    import platform
    import subprocess

    system = platform.system()
    try:
        if system == "Darwin":
            subprocess.run(["afplay", audio_file], check=True, capture_output=True)
        elif system == "Linux":
            # Try mpv, then ffplay, then aplay
            for player in ["mpv --no-video", "ffplay -nodisp -autoexit", "aplay"]:
                parts = player.split()
                try:
                    subprocess.run(
                        [*parts, audio_file], check=True, capture_output=True, timeout=30
                    )
                    return True
                except (subprocess.CalledProcessError, FileNotFoundError):
                    continue
            return False
        elif system == "Windows":
            import os

            os.startfile(audio_file)
        return True
    except Exception:
        return False


async def list_voices(language_filter: str | None = None) -> list[dict]:
    """List available TTS voices.

    Args:
        language_filter: Filter by language code (e.g., "fa", "en").

    Returns:
        List of voice dicts with name, language, gender.
    """
    if not TTS_AVAILABLE:
        return []

    try:
        voices = await edge_tts.list_voices()
        result = []
        for v in voices:
            if language_filter and not v["Locale"].startswith(language_filter):
                continue
            result.append(
                {
                    "name": v["ShortName"],
                    "language": v["Locale"],
                    "gender": v["Gender"],
                }
            )
        return result
    except Exception:
        return []
