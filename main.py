"""NEP - Personal AI Assistant entry point."""

import asyncio
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text

from nep.core import NEP
from nep.voice import get_voice_status, listen, speak_and_play

console = Console()


def print_banner():
    """Print NEP startup banner."""
    banner = Text()
    banner.append("███╗   ██╗", style="bold cyan")
    banner.append("███████╗", style="bold blue")
    banner.append("██████╗ \n", style="bold magenta")
    banner.append("████╗  ██║", style="bold cyan")
    banner.append("██╔════╝", style="bold blue")
    banner.append("██╔══██╗\n", style="bold magenta")
    banner.append("██╔██╗ ██║", style="bold cyan")
    banner.append("█████╗  ", style="bold blue")
    banner.append("██████╔╝\n", style="bold magenta")
    banner.append("██║╚██╗██║", style="bold cyan")
    banner.append("██╔══╝  ", style="bold blue")
    banner.append("██╔═══╝ \n", style="bold magenta")
    banner.append("██║ ╚████║", style="bold cyan")
    banner.append("███████╗", style="bold blue")
    banner.append("██║     \n", style="bold magenta")
    banner.append("╚═╝  ╚═══╝", style="bold cyan")
    banner.append("╚══════╝", style="bold blue")
    banner.append("╚═╝     \n", style="bold magenta")

    console.print(Panel(banner, title="[bold green]v0.2.0[/]", subtitle="[dim]Your Personal AI Assistant[/]"))


def print_voice_status():
    """Print voice capabilities status."""
    status = get_voice_status()
    console.print("\n[bold]Voice Status:[/]")
    if status["stt"]:
        console.print("  [green]●[/] Microphone (Speech-to-Text): Ready")
    else:
        console.print("  [yellow]○[/] Microphone: Not available (install pyaudio)")
    if status["tts"]:
        console.print("  [green]●[/] Speaker (Text-to-Speech): Ready")
    else:
        console.print("  [yellow]○[/] Speaker: Not available (install edge-tts)")
    console.print()


def main():
    """Main entry point for NEP."""
    print_banner()

    # Check for --voice flag
    voice_mode = "--voice" in sys.argv or "-v" in sys.argv

    nep = NEP()

    console.print("\n[dim]Initializing NEP...[/]")

    if not nep.initialize():
        console.print(
            "\n[red bold]Error:[/] GEMINI_API_KEY not set or invalid.\n"
            "\n[yellow]To get a free API key:[/]"
            "\n  1. Go to https://aistudio.google.com/apikey"
            "\n  2. Create a key"
            "\n  3. Set it: [green]export GEMINI_API_KEY='your-key-here'[/]"
            "\n     Or add to .env file: [green]GEMINI_API_KEY=your-key-here[/]\n"
        )
        sys.exit(1)

    console.print("[green]NEP is online.[/] Type [bold]/help[/] for commands or just chat.")

    if voice_mode:
        print_voice_status()
        console.print("[dim]Voice mode: say '/voice' to toggle, or hold Enter to speak.[/]\n")
    else:
        console.print("[dim]Tip: Run with --voice flag for voice mode.[/]\n")

    # Track voice toggle state
    voice_active = voice_mode

    while True:
        try:
            # Voice input mode
            if voice_active and get_voice_status()["stt"]:
                console.print("[bold cyan]You>[/] [dim](listening...)[/]", end="")
                text = listen(timeout=5, phrase_limit=15)
                if text:
                    console.print(f"\r[bold cyan]You>[/] {text}")
                    user_input = text
                else:
                    console.print("\r[bold cyan]You>[/] [dim](no speech detected, type instead)[/]")
                    user_input = console.input("[bold cyan]You>[/] ").strip()
            else:
                user_input = console.input("[bold cyan]You>[/] ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "/quit", "/exit"):
                goodbye = "Goodbye, Boss. NEP signing off."
                console.print(f"\n[dim]{goodbye}[/]\n")
                if voice_active and get_voice_status()["tts"]:
                    asyncio.run(speak_and_play(goodbye))
                break

            # Toggle voice mode
            if user_input.lower() == "/voice":
                voice_active = not voice_active
                state = "ON" if voice_active else "OFF"
                console.print(f"\n[bold green]NEP>[/] Voice mode: {state}\n")
                if voice_active:
                    print_voice_status()
                continue

            # Process input
            response = nep.process(user_input)

            # Render as markdown if it contains formatting
            if any(c in response for c in ("```", "**", "- ", "# ")):
                console.print()
                console.print(Markdown(response))
                console.print()
            else:
                console.print(f"\n[bold green]NEP>[/] {response}\n")

            # Speak response if voice is active
            if voice_active and get_voice_status()["tts"]:
                # Don't speak code blocks or very long responses
                clean_response = response.replace("```", "").strip()
                if len(clean_response) < 500:
                    asyncio.run(speak_and_play(clean_response))

        except KeyboardInterrupt:
            console.print("\n\n[dim]NEP signing off. See you later, Boss.[/]\n")
            break
        except EOFError:
            break


if __name__ == "__main__":
    main()
