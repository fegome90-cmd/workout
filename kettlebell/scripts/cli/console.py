"""Rich console utilities for CLI output."""

from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn
from rich.table import Table

from scripts.cli.models.session import ValidSession

# Global console instance
console = Console()


def error(message: str) -> None:
    """Print error message in red."""
    console.print(f"[red]✖ Error:[/red] {message}")


def success(message: str) -> None:
    """Print success message in green."""
    console.print(f"[green]✓ {message}[/green]")


def info(message: str) -> None:
    """Print info message in blue."""
    console.print(f"[blue]ℹ {message}[/blue]")


def warning(message: str) -> None:
    """Print warning message in yellow."""
    console.print(f"[yellow]⚠ Warning:[/yellow] {message}")


def create_progress() -> Progress:
    """Create a Rich progress bar."""
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    )


def _add_block_a_rows(table: Table, session: ValidSession) -> None:
    """Add rows for Block A to the table."""
    for ex in session.block_a.exercises:
        table.add_row(
            "Block A",
            ex.name,
            str(ex.reps),
            f"{session.pair_weight}kg",
            ex.notes or "-",
        )
    table.add_row("", "", "", "", "")


def _add_accessory_rows(table: Table, session: ValidSession) -> None:
    """Add rows for Accessory exercises to the table."""
    if not session.accessory or not session.accessory.exercises:
        return

    for i, ex in enumerate(session.accessory.exercises):
        block_label = "Accessory" if i == 0 else ""
        table.add_row(
            block_label,
            ex.name,
            str(ex.reps),
            f"{session.single_weight}kg",
            ex.notes or "-",
        )
    table.add_row("", "", "", "", "")


def _add_block_b_rows(table: Table, session: ValidSession) -> None:
    """Add rows for Block B finishers to the table."""
    if not session.block_b or not session.block_b.exercises:
        return

    for i, ex in enumerate(session.block_b.exercises):
        is_first = i == 0
        block_label = "Block B" if is_first else ""

        # Determine weight based on load_kg
        if ex.load_kg == session.heavy_weight:
            weight = f"{session.heavy_weight}kg"
        elif ex.load_kg == session.single_weight:
            weight = f"{session.single_weight}kg"
        else:
            weight = "BW" if ex.load_kg is None else f"{ex.load_kg}kg"

        table.add_row(
            block_label,
            ex.name,
            "-",
            weight,
            ex.notes or "-",
        )


def print_session_preview_table(session: ValidSession) -> Table:
    """Create a Rich table for session preview.

    Args:
        session: Session object to display

    Returns:
        Rich Table with session details
    """
    table = Table(
        title=f"📋 {session.title}",
        show_header=True,
        header_style="bold cyan",
        box=None,
    )

    # Add columns
    table.add_column("Block", style="cyan", width=10)
    table.add_column("Ejercicio", style="white", width=25)
    table.add_column("Reps", justify="right", width=8)
    table.add_column("Peso", justify="right", width=8)
    table.add_column("Notas", style="dim", width=20)

    # Add rows using helpers
    _add_block_a_rows(table, session)
    _add_accessory_rows(table, session)
    _add_block_b_rows(table, session)

    return table


def print_session_summary(session: ValidSession) -> Panel:
    """Create a Rich panel with session summary.

    Args:
        session: Session object

    Returns:
        Rich Panel with summary
    """
    weights_info = (
        f"Pair {session.pair_weight}kg | "
        f"Single {session.single_weight}kg | "
        f"Heavy {session.heavy_weight}kg"
    )
    summary = f"""[bold]Día:[/bold] {session.day_type.value}
[bold]Énfasis:[/bold] {session.emphasis.value}
[bold]Pesos:[/bold] {weights_info}
[bold]Block A:[/bold] {session.block_a.rounds} rondas × {len(session.block_a.exercises)} ejercicios
[bold]Total Volume:[/bold] {session.total_volume()} reps"""

    return Panel(
        summary,
        title="📊 Resumen de Sesión",
        border_style="cyan",
    )


def print_success_panel(title: str, message: str) -> Panel:
    """Create a success panel."""
    return Panel(
        f"[green]{message}[/green]",
        title=f"✅ {title}",
        border_style="green",
    )


def print_error_panel(title: str, message: str) -> Panel:
    """Create an error panel."""
    return Panel(
        f"[red]{message}[/red]",
        title=f"❌ {title}",
        border_style="red",
    )
