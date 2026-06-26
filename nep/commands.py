"""NEP bot commands - utility functions for the Telegram bot."""

from datetime import datetime


def get_time() -> str:
    """Get current date and time."""
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")


def search_web(query: str) -> str:
    """Return a Google search link."""
    search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    return f"🔍 Search: {search_url}"
