"""NEP system commands - execute actions on the system."""

import os
import platform
import subprocess
import webbrowser
from datetime import datetime


def get_time() -> str:
    """Get current date and time."""
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")


def get_system_info() -> str:
    """Get basic system information."""
    return (
        f"OS: {platform.system()} {platform.release()}\n"
        f"Machine: {platform.machine()}\n"
        f"Python: {platform.python_version()}"
    )


def open_website(url: str) -> str:
    """Open a URL in the default browser."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        webbrowser.open(url)
        return f"Opening {url}"
    except Exception as e:
        return f"Failed to open URL: {e}"


def search_web(query: str) -> str:
    """Search the web using default browser."""
    search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    return open_website(search_url)


def run_shell(command: str) -> str:
    """Run a shell command and return output."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        output = result.stdout.strip()
        if result.returncode != 0 and result.stderr:
            output += f"\nError: {result.stderr.strip()}"
        return output or "(no output)"
    except subprocess.TimeoutExpired:
        return "Command timed out (10s limit)"
    except Exception as e:
        return f"Failed to execute: {e}"


def open_app(app_name: str) -> str:
    """Open an application by name."""
    system = platform.system()
    try:
        if system == "Darwin":  # macOS
            subprocess.Popen(["open", "-a", app_name])
        elif system == "Windows":
            os.startfile(app_name)
        else:  # Linux
            subprocess.Popen([app_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"Opening {app_name}"
    except Exception as e:
        return f"Failed to open {app_name}: {e}"


# Command registry for NEP to use
COMMANDS = {
    "time": {"fn": get_time, "desc": "Get current date/time"},
    "sysinfo": {"fn": get_system_info, "desc": "Get system information"},
    "open": {"fn": open_website, "desc": "Open a URL"},
    "search": {"fn": search_web, "desc": "Search the web"},
    "shell": {"fn": run_shell, "desc": "Run a shell command"},
    "app": {"fn": open_app, "desc": "Open an application"},
}
