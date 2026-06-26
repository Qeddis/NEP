"""NEP - Personal AI Assistant entry point."""

import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text

from nep.core import NEP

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

    console.print(Panel(banner, title="[bold green]v0.1.0[/]", subtitle="[dim]Your Personal AI Assistant[/]"))


def main():
    """Main entry point for NEP."""
    print_banner()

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

    console.print("[green]NEP is online.[/] Type [bold]/help[/] for commands or just chat.\n")

    while True:
        try:
            user_input = console.input("[bold cyan]You>[/] ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "/quit", "/exit"):
                console.print("\n[dim]Goodbye, Boss. NEP signing off.[/]\n")
                break

            response = nep.process(user_input)

            # Render as markdown if it contains formatting
            if any(c in response for c in ("```", "**", "- ", "# ")):
                console.print()
                console.print(Markdown(response))
                console.print()
            else:
                console.print(f"\n[bold green]NEP>[/] {response}\n")

        except KeyboardInterrupt:
            console.print("\n\n[dim]NEP signing off. See you later, Boss.[/]\n")
            break
        except EOFError:
            break


if __name__ == "__main__":
    main()
