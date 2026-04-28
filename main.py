"""
main.py — CLI entry point for Meta Agent
Usage:
  python main.py                          # interactive mode
  python main.py --example               # run built-in demo
  python main.py --request "..."         # single request
"""

import argparse
import os
import subprocess
import sys

from rich.console import Console
from rich.panel import Panel

console = Console()

BANNER = """
╔══════════════════════════════════════════════════════════╗
║         Meta Agent – CX Phone Agent Generator           ║
║                Powered by Groq (LLaMA-3)                ║
╚══════════════════════════════════════════════════════════╝
"""


def run_interactive():
    from agents.meta_agent import MetaAgent
    meta = MetaAgent()
    console.print("[dim]Type your request. Type [bold]exit[/bold] to quit.[/dim]\n")
    while True:
        try:
            user_input = console.input("[bold green]> Your request:[/bold green] ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye![/dim]")
            break
        if user_input.lower() in ("exit", "quit", "q"):
            console.print("[dim]Goodbye![/dim]")
            break
        if not user_input:
            continue
        try:
            meta.process_request(user_input)
        except EnvironmentError as exc:
            console.print(f"[bold red]{exc}[/bold red]")
            sys.exit(1)
        except Exception as exc:
            console.print(f"[bold red]Error: {exc}[/bold red]")


def run_single(request: str):
    from agents.meta_agent import MetaAgent
    try:
        MetaAgent().process_request(request)
    except EnvironmentError as exc:
        console.print(f"[bold red]{exc}[/bold red]")
        sys.exit(1)


def run_example():
    example_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "examples",
        "example_appointment_bot.py"
    )
    if not os.path.exists(example_path):
        console.print("[red]Example file not found.[/red]")
        sys.exit(1)
    # subprocess list form — safe even when path has spaces
    subprocess.run([sys.executable, example_path], check=True)


def main():
    console.print(f"[bold cyan]{BANNER}[/bold cyan]")

    parser = argparse.ArgumentParser(description="Meta Agent — CX Phone Agent Generator")
    parser.add_argument("--request",  "-r", type=str, default=None, help="Natural language request")
    parser.add_argument("--example",  "-e", action="store_true",    help="Run built-in demo")
    args = parser.parse_args()

    if args.example:
        run_example()
    elif args.request:
        run_single(args.request)
    else:
        run_interactive()


if __name__ == "__main__":
    main()
