"""NEP conversation memory management."""

import json
from datetime import datetime

from .config import HISTORY_FILE


class Memory:
    """Manages conversation history for NEP."""

    def __init__(self, max_context: int = 20):
        self.max_context = max_context
        self.messages: list[dict] = []
        self._load()

    def add(self, role: str, content: str) -> None:
        """Add a message to memory."""
        self.messages.append(
            {"role": role, "content": content, "timestamp": datetime.now().isoformat()}
        )
        # Keep only recent messages for context window
        if len(self.messages) > self.max_context * 2:
            self.messages = self.messages[-self.max_context * 2 :]
        self._save()

    def get_context(self) -> list[dict]:
        """Get recent messages for API context (google-genai Content format)."""
        from google.genai import types

        recent = self.messages[-self.max_context :]
        return [
            types.Content(role=m["role"], parts=[types.Part(text=m["content"])])
            for m in recent
        ]

    def clear(self) -> None:
        """Clear all conversation history."""
        self.messages = []
        self._save()

    def _load(self) -> None:
        """Load history from disk."""
        if HISTORY_FILE.exists():
            try:
                with open(HISTORY_FILE) as f:
                    self.messages = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.messages = []

    def _save(self) -> None:
        """Save history to disk."""
        try:
            with open(HISTORY_FILE, "w") as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=2)
        except IOError:
            pass
