#!/usr/bin/env python3
"""
Training CLI - Query and manage kettlebell workout data.

Usage:
    uv run training_cli.py week        # Show Week A schedule
    uv run training_cli.py day 1       # Show Day 1 workout
    uv run training_cli.py log         # Log a new session
    uv run training_cli.py exercises   # List all exercises
"""

import logging
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path


from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import typer

app = typer.Typer(
    name="training",
    help="Kettlebell workout tracker CLI",
)
console = Console()

# Structured logger — emits to stderr so shell scripts can detect failures
logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.WARNING,
)
logger = logging.getLogger("training_cli")

DB_PATH = Path(__file__).parent.parent / "data" / "training.db"


def _ensure_db_exists() -> None:
    """Check that the database file exists."""
    if not DB_PATH.exists():
        console.print(f"[red]Error:[/red] Database not found at {DB_PATH}")
        console.print("[yellow]Hint:[/yellow] Run database migrations first")
        raise typer.Exit(1)


# Constants for block types
BLOCK_TYPE_MAIN = 1
BLOCK_TYPE_ACCESSORY = 2
BLOCK_TYPE_FINISHER = 3

WEEK_ID_DEFAULT = 1


@contextmanager
def get_connection():
    """Get database connection with automatic cleanup."""
    _ensure_db_exists()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def get_transaction():
    """Get database connection with transaction support."""
    _ensure_db_exists()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
        logger.debug("transaction committed successfully")
    except Exception as exc:
        conn.rollback()
        logger.error("transaction rolled back due to error: %s", exc)
        raise
    finally:
        conn.close()


def validate_day_number(day_number: int) -> None:
    """Validate day number is in valid range."""
    if not 1 <= day_number <= 7:
        raise typer.BadParameter("Day number must be between 1 and 7")


def validate_week_id(week_id: int) -> int:
    """Validate week ID is in valid range (1-26 for A-Z)."""
    if not 1 <= week_id <= 26:
        raise typer.BadParameter("Week ID must be between 1 and 26")
    return week_id


def _normalize_day_type(day_type: str | None) -> str:
    """Normalize day_type to lowercase for consistent comparison."""
    return (day_type or "").lower()


@app.command()
def week(
    week_id: int = typer.Option(
        WEEK_ID_DEFAULT, "--week", "-w", help="Week template ID"
    ),
) -> None:
    """Show week schedule with training types."""
    validate_week_id(week_id)
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT d.day_number, d.day_type,
                   COALESCE(t.name, 'Rest') as training_type,
                   d.notes
            FROM day_templates d
            LEFT JOIN training_types t ON d.training_type_id = t.id
            WHERE d.week_template_id = ?
            ORDER BY d.day_number
        """,
            (week_id,),
        )

        rows = cursor.fetchall()

    table = Table(title=f"Week {chr(64 + week_id)} Schedule")
    table.add_column("Day", style="cyan", width=4)
    table.add_column("Type", style="green", width=6)
    table.add_column("Training", style="yellow")
    table.add_column("Notes", style="dim")

    for row in rows:
        day_type = _normalize_day_type(row["day_type"])
        day_type_style = "bold green" if day_type == "work" else "dim"
        table.add_row(
            str(row["day_number"]),
            f"[{day_type_style}]{row['day_type']}[/{day_type_style}]",
            row["training_type"],
            row["notes"] or "",
        )

    console.print(table)


@app.command()
def day(
    day_number: int = typer.Argument(..., help="Day number (1-7)"),
    week_id: int = typer.Option(
        WEEK_ID_DEFAULT, "--week", "-w", help="Week template ID"
    ),
    warmup: bool = typer.Option(
        False, "--warmup", help="Show warm-up block before main work"
    ),
) -> None:
    """Show detailed workout for a specific day."""
    validate_day_number(day_number)
    validate_week_id(week_id)

    with get_connection() as conn:
        cursor = conn.cursor()

        # Get day info
        cursor.execute(
            """
            SELECT d.id, d.day_type, t.name as training_type, d.notes
            FROM day_templates d
            LEFT JOIN training_types t ON d.training_type_id = t.id
            WHERE d.week_template_id = ? AND d.day_number = ?
        """,
            (week_id, day_number),
        )

        day_info = cursor.fetchone()

        if not day_info:
            console.print(
                f"[red]Error:[/red] Day {day_number} not found in week {week_id}"
            )
            raise typer.Exit(1)

        if _normalize_day_type(day_info["day_type"]) == "rest":
            console.print(
                Panel(
                    f"[dim]{day_info['notes'] or 'Rest day'}[/dim]",
                    title=f"[yellow]Day {day_number} - Rest[/yellow]",
                    border_style="yellow",
                )
            )
            return

        console.print(
            Panel(
                f"[dim]{day_info['notes'] or ''}[/dim]",
                title=f"[green]Day {day_number} - {day_info['training_type']}[/green]",
                border_style="green",
            )
        )

        # Warm-up block (optional, shown with --warmup flag)
        if warmup:
            cursor.execute(
                """
                SELECT e.name, wt.sets, wt.reps_per_set,
                       wt.duration_seconds, wt.notes
                FROM day_warmup_templates wt
                JOIN exercises e ON wt.exercise_id = e.id
                WHERE wt.day_template_id = ?
                ORDER BY wt.sequence_order
            """,
                (day_info["id"],),
            )

            warmup_rows = cursor.fetchall()
            if warmup_rows:
                wtable = Table(title="Warm-up", border_style="dim")
                wtable.add_column("Exercise", style="dim cyan")
                wtable.add_column("Sets", style="dim yellow")
                wtable.add_column("Detail", style="dim")
                wtable.add_column("Notes", style="dim")

                for wr in warmup_rows:
                    sets = str(wr["sets"] or 1)
                    if wr["reps_per_set"]:
                        detail = f"{wr['reps_per_set']} reps"
                    elif wr["duration_seconds"]:
                        mins = wr["duration_seconds"] // 60
                        secs = wr["duration_seconds"] % 60
                        detail = f"{mins}:{secs:02d}" if mins else f"{secs}s"
                    else:
                        detail = "—"
                    wtable.add_row(wr["name"], sets, detail, wr["notes"] or "")

                console.print(wtable)
                console.print()

        # Block A
        cursor.execute(
            """
            SELECT e.name, bet.sets, bet.reps_per_set, bet.suggested_weight_kg,
                   bet.weight_is_per_kettlebell
            FROM block_exercise_templates bet
            JOIN exercises e ON bet.exercise_id = e.id
            JOIN day_block_templates dbt ON bet.day_block_template_id = dbt.id
            WHERE dbt.day_template_id = ? AND dbt.block_type_id = ?
            ORDER BY bet.sequence_order
        """,
            (day_info["id"], BLOCK_TYPE_MAIN),
        )

        block_a = cursor.fetchall()

        if block_a:
            table = Table(title="Block A (Circuit)")
            table.add_column("Exercise", style="cyan")
            table.add_column("Sets", style="yellow")
            table.add_column("Reps", style="yellow")
            table.add_column("Weight", style="green")

            total_reps = 0
            for row in block_a:
                w = row["suggested_weight_kg"]
                weight_str = f"{w:.0f}kg" if w else "—"
                if w and row["weight_is_per_kettlebell"]:
                    weight_str = f"2x{weight_str}"
                reps = row["sets"] * row["reps_per_set"]
                total_reps += reps
                table.add_row(
                    row["name"], str(row["sets"]), str(row["reps_per_set"]), weight_str
                )

            console.print(table)
            console.print(f"[dim]Total Block A reps: {total_reps}[/dim]\n")

        # Accessory
        cursor.execute(
            """
            SELECT e.name, bet.sets, bet.reps_per_set
            FROM block_exercise_templates bet
            JOIN exercises e ON bet.exercise_id = e.id
            JOIN day_block_templates dbt ON bet.day_block_template_id = dbt.id
            WHERE dbt.day_template_id = ? AND dbt.block_type_id = ?
        """,
            (day_info["id"], BLOCK_TYPE_ACCESSORY),
        )

        accessory = cursor.fetchall()

        if accessory:
            table = Table(title="Accessory")
            table.add_column("Exercise", style="cyan")
            table.add_column("Sets x Reps", style="yellow")
            table.add_column("Total", style="green")

            for row in accessory:
                total = row["sets"] * row["reps_per_set"]
                table.add_row(
                    row["name"], f"{row['sets']}x{row['reps_per_set']}", str(total)
                )

            console.print(table)
            console.print()

        # Block B (Finishers)
        cursor.execute(
            """
            SELECT ft.subsection_code, ft.emphasis, e.name, ft.weight_kg,
                   ft.reps_per_side, ft.total_reps, ft.duration_seconds, ft.notes
            FROM finisher_templates ft
            JOIN exercises e ON ft.exercise_id = e.id
            JOIN day_block_templates dbt ON ft.day_block_template_id = dbt.id
            WHERE dbt.day_template_id = ? AND dbt.block_type_id = ?
            ORDER BY ft.sequence_order
        """,
            (day_info["id"], BLOCK_TYPE_FINISHER),
        )

        finishers = cursor.fetchall()

        if finishers:
            table = Table(title="Block B (Finishers)")
            table.add_column("#", style="dim", width=3)
            table.add_column("Emphasis", style="cyan")
            table.add_column("Exercise", style="green")
            table.add_column("Weight", style="yellow")
            table.add_column("Reps", style="yellow")
            table.add_column("Notes", style="dim")

            for row in finishers:
                weight_str = f"{row['weight_kg']:.0f}kg" if row["weight_kg"] else ""
                if row["reps_per_side"]:
                    reps_str = f"{row['reps_per_side']}/side ({row['total_reps']})"
                elif row["total_reps"]:
                    reps_str = str(row["total_reps"])
                elif row["duration_seconds"]:
                    reps_str = f"{row['duration_seconds']}s"
                else:
                    reps_str = ""

                table.add_row(
                    row["subsection_code"],
                    row["emphasis"] or "",
                    row["name"],
                    weight_str,
                    reps_str,
                    row["notes"] or "",
                )

            console.print(table)


@app.command()
def exercises(
    category: str | None = typer.Option(
        None, "--category", "-c", help="Filter by category"
    ),
) -> None:
    """List all exercises in the catalog."""
    with get_connection() as conn:
        cursor = conn.cursor()

        if category:
            cursor.execute(
                """
                SELECT name, category, equipment, weight_type, description
                FROM exercises
                WHERE category = ?
                ORDER BY name
            """,
                (category,),
            )
        else:
            cursor.execute("""
                SELECT name, category, equipment, weight_type, description
                FROM exercises
                ORDER BY category, name
            """)

        rows = cursor.fetchall()

    table = Table(title="Exercise Catalog")
    table.add_column("Exercise", style="cyan")
    table.add_column("Category", style="green")
    table.add_column("Equipment", style="yellow")
    table.add_column("Type", style="dim")
    table.add_column("Description", style="dim")

    for row in rows:
        table.add_row(
            row["name"],
            row["category"],
            row["equipment"],
            row["weight_type"] or "",
            row["description"] or "",
        )

    console.print(table)


@app.command()
def log(
    day_number: int = typer.Argument(..., help="Day number (1-7)"),
    energy: int = typer.Option(
        3, "--energy", "-e", help="Energy level 1-5", min=1, max=5
    ),
    notes: str = typer.Option("", "--notes", "-n", help="Session notes"),
) -> None:
    """Log a training session for today."""
    validate_day_number(day_number)

    try:
        with get_transaction() as conn:
            cursor = conn.cursor()

            # Get day template
            cursor.execute(
                """
                SELECT id FROM day_templates
                WHERE week_template_id = ? AND day_number = ?
            """,
                (WEEK_ID_DEFAULT, day_number),
            )

            day_template = cursor.fetchone()

            if not day_template:
                console.print(f"[red]Error:[/red] Day {day_number} not found")
                raise typer.Exit(1)

            today = date.today().isoformat()

            cursor.execute(
                """
                INSERT INTO training_sessions (date, day_template_id, week_template_id, energy_level, notes)
                VALUES (?, ?, ?, ?, ?)
            """,
                (today, day_template["id"], WEEK_ID_DEFAULT, energy, notes),
            )

            session_id = cursor.lastrowid

        console.print(
            f"[green]Session logged:[/green] Day {day_number} on {today} (ID: {session_id})"
        )

    except sqlite3.IntegrityError as e:
        logger.error(
            "integrity error while logging session (day=%d): %s", day_number, e
        )
        console.print(f"[red]Database error:[/red] {e}")
        raise typer.Exit(1)
    except Exception as e:
        logger.error(
            "unexpected error while logging session (day=%d): %s", day_number, e
        )
        console.print(f"[red]Unexpected error:[/red] {e}")
        raise typer.Exit(1)


@app.command()
def history(
    limit: int = typer.Option(
        10, "--limit", "-l", help="Number of sessions", min=1, max=100
    ),
) -> None:
    """Show recent training sessions."""
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT s.id, s.date, d.day_number, t.name as training_type, s.energy_level, s.notes
            FROM training_sessions s
            JOIN day_templates d ON s.day_template_id = d.id
            LEFT JOIN training_types t ON d.training_type_id = t.id
            ORDER BY s.date DESC
            LIMIT ?
        """,
            (limit,),
        )

        rows = cursor.fetchall()

    if not rows:
        console.print("[dim]No sessions logged yet[/dim]")
        return

    table = Table(title="Recent Sessions")
    table.add_column("ID", style="dim")
    table.add_column("Date", style="cyan")
    table.add_column("Day", style="yellow")
    table.add_column("Type", style="green")
    table.add_column("Energy", style="magenta")
    table.add_column("Notes", style="dim")

    for row in rows:
        energy_level = row["energy_level"] or 3  # Default to 3 if NULL
        energy_bar = "●" * energy_level + "○" * (5 - energy_level)
        table.add_row(
            str(row["id"]),
            row["date"],
            str(row["day_number"]),
            row["training_type"] or "Rest",
            energy_bar,
            row["notes"] or "",
        )

    console.print(table)


if __name__ == "__main__":
    app()
