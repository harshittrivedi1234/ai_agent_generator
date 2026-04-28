"""
examples/example_appointment_bot.py
-------------------------------------
Assessment Example — Full input to output pipeline.
Run: python examples/example_appointment_bot.py
"""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from agents.meta_agent import MetaAgent
from functions.executor import FunctionExecutor

console = Console()

USER_REQUEST = (
    "Create a support bot for appointment booking. "
    "It should greet, ask for the caller's name and preferred date, "
    "and confirm availability via an API."
)


def main():
    console.print(Panel.fit(
        "[bold white]Meta Agent — Full Example Run[/bold white]\n"
        "[dim]Appointment Booking CX Bot[/dim]",
        border_style="bright_blue"
    ))

    meta   = MetaAgent(output_dir="output")
    config = meta.process_request(USER_REQUEST)

    console.print("\n[bold bright_blue]── Function Execution Demo ──[/bold bright_blue]")
    executor = FunctionExecutor(config, mock=True)

    if executor.list_functions():
        fn_name = executor.list_functions()[0]
        console.print(f"\nCalling [bold yellow]{fn_name}()[/bold yellow] in mock mode...\n")

        fn_def = next(fn for fn in config.functions if fn.name == fn_name)
        sample_args = {}
        for param_name, param_info in fn_def.parameters.items():
            ptype = param_info.get("type", "string") if isinstance(param_info, dict) else "string"
            sample_args[param_name] = f"sample_{param_name}" if ptype == "string" else 1

        result = executor.execute(fn_name, sample_args)
        console.print(Syntax(json.dumps(result, indent=2, default=str), "json", theme="monokai"))

    console.print(Panel.fit(
        "[bold green]✓ Example completed![/bold green]\n"
        f"Agent    : [cyan]{config.agent_name}[/cyan]\n"
        f"Functions: [cyan]{len(config.functions)}[/cyan]\n"
        f"Steps    : [cyan]{len(config.conversation_flow)}[/cyan]\n\n"
        "[dim]JSON saved in /output directory[/dim]",
        border_style="green"
    ))


if __name__ == "__main__":
    main()
