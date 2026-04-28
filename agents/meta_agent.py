"""
agents/meta_agent.py
--------------------
MetaAgent: Orchestrates AgentCreator + FunctionCreator, merges results,
saves JSON output.
"""

import json
import os
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from agents.agent_creator import AgentCreatorAgent
from agents.function_creator import FunctionCreatorAgent
from agents.models import CXAgentConfig

console = Console()


class MetaAgent:
    def __init__(self, output_dir: str = "output"):
        self.agent_creator    = AgentCreatorAgent()
        self.function_creator = FunctionCreatorAgent()
        self.output_dir       = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def process_request(self, user_request: str) -> CXAgentConfig:
        console.print(Panel.fit(
            f"[bold cyan]Request[/bold cyan]\n\n{user_request}",
            border_style="cyan"
        ))

        console.print("[cyan]Sub-Agent 1: Designing agent structure...[/cyan]")
        agent_config = self.agent_creator.create_agent(user_request)
        console.print("[bold green]✓[/bold green] Agent structure created.")

        console.print("[cyan]Sub-Agent 2: Defining API functions...[/cyan]")
        functions = self.function_creator.create_functions(user_request)
        console.print(f"[bold green]✓[/bold green] {len(functions)} function(s) defined.")

        agent_config.functions = functions
        console.print("[bold green]✓[/bold green] Merged successfully.")

        output_path = self._save(agent_config)
        console.print(f"[bold green]✓[/bold green] Saved → [underline]{output_path}[/underline]")

        self._print_summary(agent_config)
        return agent_config

    def _save(self, config: CXAgentConfig) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename  = f"{config.agent_id}_{timestamp}.json"
        filepath  = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(config.to_dict(), fh, indent=2, default=str)
        return filepath

    def _print_summary(self, config: CXAgentConfig):
        console.print("\n")
        console.print(Panel.fit("[bold white]Generated CX Agent — Summary[/bold white]", border_style="green"))

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Key",   style="bold cyan", width=28)
        table.add_column("Value", style="white")
        table.add_row("Agent ID",    config.agent_id)
        table.add_row("Name",        config.agent_name)
        table.add_row("Use Case",    config.use_case)
        table.add_row("Industry",    config.industry)
        table.add_row("Voice",       f"{config.voice.name} ({config.voice.gender})")
        table.add_row("Flow Steps",  str(len(config.conversation_flow)))
        table.add_row("Functions",   str(len(config.functions)))
        console.print(table)

        if config.conversation_flow:
            console.print("\n[bold cyan]── Conversation Flow ──[/bold cyan]")
            for i, step in enumerate(config.conversation_flow, 1):
                fn = f" [→ {step.function_call}()]" if step.function_call else ""
                console.print(f"  [white]{i}.[/white] [bold]{step.step_id}[/bold]{fn}")
                preview = step.agent_says[:90] + "..." if len(step.agent_says) > 90 else step.agent_says
                console.print(f"     [dim]{preview}[/dim]")

        if config.functions:
            console.print("\n[bold cyan]── API Functions ──[/bold cyan]")
            for fn in config.functions:
                params = ", ".join(fn.parameters.keys())
                console.print(f"  [bold yellow]{fn.name}[/bold yellow]([dim]{params}[/dim])")
                console.print(f"     [dim]{fn.description}[/dim]")
                console.print(f"     [blue]{fn.method} {fn.endpoint}[/blue]")

        console.print("\n")
