"""ASCII banner and welcome screen for the kettlebell CLI.

Uses Bangen's rendering engine for visually rich terminal banners.
"""

from __future__ import annotations

from dataclasses import dataclass

import pyfiglet
from rich import box
from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from bangen import render_section

APP_NAME = "kettlebell-tracker"
VERSION = "0.2.0"
BANNER_TEXT = "KETTLEBELL"
DEFAULT_FONT = "ansi_shadow"
DEFAULT_COLOR = "green"


@dataclass(frozen=True)
class Command:
    """A CLI command entry for the welcome screen."""

    command: str
    description: str


DEFAULT_COMMANDS = (
    Command("session create <title>", "Crear nueva sesion de entrenamiento"),
    Command("session list", "Listar sesiones guardadas"),
    Command("plan week <n>", "Generar semana completa (4 dias)"),
    Command("version", "Mostrar version del CLI"),
)


def _build_commands_table(commands: tuple[Command, ...]) -> Table:
    """Build a Rich Table from command entries."""
    table = Table(show_header=True, header_style="bold cyan", box=None)
    table.add_column("Command", style=DEFAULT_COLOR)
    table.add_column("Description", style="dim")
    for cmd in commands:
        table.add_row(cmd.command, cmd.description)
    return table


def print_welcome(console: Console) -> None:
    """Print welcome banner using Bangen's rendering engine.

    Headline renders outside the panel for full terminal width,
    avoiding wrapping on narrower terminals.
    """
    # Headline: full width, no panel constraint — wide pyfiglet to prevent wrapping
    console.print()
    figlet = pyfiglet.Figlet(font=DEFAULT_FONT, width=200)
    art = figlet.renderText(BANNER_TEXT).rstrip("\n")
    console.print(Text(art, style=DEFAULT_COLOR))

    # Info + Commands: inside a HEAVY panel
    body_lines = [
        f"[bold]{APP_NAME}[/bold] v{VERSION}",
        "[dim]Genera rutinas de kettlebell con estructura "
        "Block A + Accessory + Block B[/dim]",
    ]
    body_section = render_section(body_lines, title="Welcome")

    commands_table = _build_commands_table(DEFAULT_COMMANDS)
    commands_panel = Panel(
        commands_table,
        title="Quick Commands",
        border_style=DEFAULT_COLOR,
        box=box.ROUNDED,
        padding=(0, 1),
    )

    content = Group(body_section, commands_panel)
    panel = Panel(
        content,
        title="Kettlebell",
        border_style=DEFAULT_COLOR,
        box=box.HEAVY,
        padding=(1, 2),
    )

    console.print(panel)
