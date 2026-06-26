"""NEP core - the brain of the assistant."""

from google import genai

from .commands import get_time, search_web, open_website, run_shell, open_app
from .config import GEMINI_API_KEY, MODEL_NAME, NEP_SYSTEM_PROMPT
from .memory import Memory


class NEP:
    """The NEP AI assistant core."""

    def __init__(self):
        self.memory = Memory()
        self._client = None
        self._chat = None

    def initialize(self) -> bool:
        """Initialize the Gemini model. Returns True if successful."""
        if not GEMINI_API_KEY:
            return False

        try:
            self._client = genai.Client(api_key=GEMINI_API_KEY)
            # Start chat with history
            history = self.memory.get_context()
            self._chat = self._client.chats.create(
                model=MODEL_NAME,
                config=genai.types.GenerateContentConfig(
                    system_instruction=NEP_SYSTEM_PROMPT,
                ),
                history=history if history else None,
            )
            return True
        except Exception:
            return False

    def process(self, user_input: str) -> str:
        """Process user input and return NEP's response."""
        # Check for built-in commands first
        command_result = self._handle_command(user_input)
        if command_result:
            return command_result

        # Send to Gemini
        try:
            self.memory.add("user", user_input)
            response = self._chat.send_message(user_input)
            reply = response.text.strip()
            self.memory.add("model", reply)
            return reply
        except Exception as e:
            return f"Sorry Boss, I encountered an error: {e}"

    def _handle_command(self, text: str) -> str | None:
        """Check if input is a direct command. Returns result or None."""
        lower = text.lower().strip()

        # Direct command shortcuts
        if lower in ("time", "what time is it", "date"):
            return f"Current time: {get_time()}"

        if lower.startswith("/search "):
            query = text[8:].strip()
            return search_web(query)

        if lower.startswith("/open "):
            url = text[6:].strip()
            return open_website(url)

        if lower.startswith("/shell "):
            cmd = text[7:].strip()
            return f"```\n{run_shell(cmd)}\n```"

        if lower.startswith("/app "):
            app = text[5:].strip()
            return open_app(app)

        if lower == "/help":
            return self._help_text()

        if lower in ("/clear", "/reset"):
            self.memory.clear()
            self._chat = self._client.chats.create(
                model=MODEL_NAME,
                config=genai.types.GenerateContentConfig(
                    system_instruction=NEP_SYSTEM_PROMPT,
                ),
            )
            return "Memory cleared. Fresh start, Boss."

        return None

    def _help_text(self) -> str:
        """Return help text for available commands."""
        lines = [
            "Available commands:",
            "",
            "  /search <query>  - Search the web",
            "  /open <url>      - Open a website",
            "  /shell <cmd>     - Run a shell command",
            "  /app <name>      - Open an application",
            "  /voice           - Toggle voice mode on/off",
            "  /clear           - Clear conversation history",
            "  /help            - Show this help",
            "",
            "Or just chat with me naturally!",
            "Run with --voice flag for voice input/output.",
        ]
        return "\n".join(lines)
