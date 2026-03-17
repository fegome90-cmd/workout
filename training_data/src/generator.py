#!/usr/bin/env python3
"""
Workout Generator - Extended CLI for smart routine generation.

Usage:
    uv run python src/generator.py muscle shoulders
    uv run python src/generator.py preset "Leg Day"
    uv run python src/generator.py build --goal strength --target shoulders,legs
"""

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import typer

app = typer.Typer(
    name="generator",
    help="Smart workout generator and exercise finder",
)
console = Console()

DB_PATH = Path(__file__).parent.parent / "data" / "training.db"

# Constants for exercise categories
CATEGORY_BALLISTIC = "ballistic"
CATEGORY_GRIND = "grind"
CATEGORY_ACCESSORY = "accessory"
CATEGORY_CONDITIONING = "conditioning"

# Constants for workout building
BLOCK_A_LIMIT = 4
ACCESSORY_LIMIT = 1
FINISHER_LIMIT = 3
EXERCISE_QUERY_LIMIT = 10

# Valid muscle groups (from DB)
VALID_MUSCLE_GROUPS = {
    "abs",
    "calves",
    "glutes",
    "hamstrings",
    "posterior_chain",
    "quads",
    "back",
    "biceps",
    "chest",
    "grip",
    "shoulders",
    "triceps",
    "core",
    "full_body",
    "obliques",
}


def _parse_json_field(value: str | None, default: list[str] | None = None) -> list[str]:
    """Parse JSON field safely with fallback."""
    if default is None:
        default = []
    if not value:
        return default
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return default


def _validate_muscle_groups(muscles: list[str]) -> None:
    """Validate muscle groups against whitelist."""
    invalid = set(muscles) - VALID_MUSCLE_GROUPS
    if invalid:
        raise typer.BadParameter(
            f"Invalid muscle groups: {', '.join(sorted(invalid))}. "
            f"Valid: {', '.join(sorted(VALID_MUSCLE_GROUPS))}"
        )


@contextmanager
def get_connection():
    """Get database connection."""
    # Check DB exists first
    if not DB_PATH.exists():
        console.print(f"[red]Error:[/red] Database not found at {DB_PATH}")
        raise typer.Exit(1)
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
    if not DB_PATH.exists():
        console.print(f"[red]Error:[/red] Database not found at {DB_PATH}")
        raise typer.Exit(1)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@app.command()
def muscles() -> None:
    """List all muscle groups with categories."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, category, description 
            FROM muscle_groups 
            ORDER BY category, name
        """)
        rows = cursor.fetchall()

    table = Table(title="Muscle Groups")
    table.add_column("Muscle", style="cyan")
    table.add_column("Category", style="green")
    table.add_column("Description", style="dim")

    for row in rows:
        table.add_row(row["name"], row["category"], row["description"] or "")

    console.print(table)


@app.command()
def muscle(
    muscle_group: str = typer.Argument(
        ..., help="Muscle group name (e.g., 'shoulders', 'quads')"
    ),
    emphasis: Optional[str] = typer.Option(
        None,
        "--emphasis",
        "-e",
        help="Filter by emphasis: primary, secondary, tertiary",
    ),
) -> None:
    """Find exercises targeting a specific muscle group."""
    with get_connection() as conn:
        cursor = conn.cursor()

        query = """
            SELECT 
                e.name as exercise,
                e.category,
                e.equipment,
                em.emphasis,
                ed.movement_pattern
            FROM exercises e
            JOIN exercise_muscles em ON e.id = em.exercise_id
            JOIN muscle_groups mg ON em.muscle_group_id = mg.id
            LEFT JOIN exercise_dictionary ed ON e.name = ed.canonical_name
            WHERE mg.name = ?
        """
        params = [muscle_group.lower()]

        if emphasis:
            query += " AND em.emphasis = ?"
            params.append(emphasis)

        query += " ORDER BY em.emphasis, e.name"

        cursor.execute(query, params)
        rows = cursor.fetchall()

    if not rows:
        console.print(
            f"[yellow]No exercises found for muscle group: {muscle_group}[/yellow]"
        )
        return

    table = Table(title=f"Exercises for: {muscle_group}")
    table.add_column("Exercise", style="cyan")
    table.add_column("Category", style="green")
    table.add_column("Equipment", style="yellow")
    table.add_column("Emphasis", style="magenta")
    table.add_column("Pattern", style="blue")

    for row in rows:
        table.add_row(
            row["exercise"],
            row["category"],
            row["equipment"],
            f"[{row['emphasis']}]",
            row["movement_pattern"] or "",
        )

    console.print(table)
    console.print(f"\n[dim]Found {len(rows)} exercises[/dim]")


@app.command()
def pattern(
    movement: str = typer.Argument(
        ..., help="Movement pattern (e.g., 'hinge', 'squat', 'press_vertical')"
    ),
) -> None:
    """Find exercises by movement pattern."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT 
                e.name,
                e.category,
                ed.movement_pattern,
                ed.primary_muscles
            FROM exercises e
            JOIN exercise_dictionary ed ON e.name = ed.canonical_name
            WHERE ed.movement_pattern = ?
            ORDER BY e.category, e.name
        """,
            (movement,),
        )
        rows = cursor.fetchall()

    if not rows:
        console.print(f"[yellow]No exercises found for pattern: {movement}[/yellow]")
        return

    table = Table(title=f"Exercises - Movement Pattern: {movement}")
    table.add_column("Exercise", style="cyan")
    table.add_column("Category", style="green")
    table.add_column("Primary Muscles", style="yellow")

    for row in rows:
        muscles = _parse_json_field(row["primary_muscles"])
        table.add_row(row["name"], row["category"], ", ".join(muscles))

    console.print(table)


@app.command()
def presets(
    goal: Optional[str] = typer.Option(
        None,
        "--goal",
        "-g",
        help="Filter by goal: strength, hypertrophy, endurance, technique, fat_loss",
    ),
) -> None:
    """List available workout presets."""
    with get_connection() as conn:
        cursor = conn.cursor()

        query = "SELECT * FROM workout_presets"
        if goal:
            query += " WHERE goal = ?"
            cursor.execute(query, (goal,))
        else:
            cursor.execute(query)

        rows = cursor.fetchall()

    table = Table(title="Workout Presets")
    table.add_column("Name", style="cyan")
    table.add_column("Goal", style="green")
    table.add_column("Duration", style="yellow")
    table.add_column("Intensity", style="magenta")
    table.add_column("Target Muscles", style="blue")

    for row in rows:
        target = _parse_json_field(row["target_muscles"])
        table.add_row(
            row["name"],
            row["goal"],
            f"{row['duration_minutes']} min",
            row["intensity_level"],
            ", ".join(target[:3]),  # Show first 3
        )

    console.print(table)


@app.command()
def preset(name: str = typer.Argument(..., help="Preset name")) -> None:
    """Show details of a specific preset."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM workout_presets WHERE name = ?", (name,))
        row = cursor.fetchone()

    if not row:
        console.print(f"[red]Preset not found: {name}[/red]")
        return

    target = _parse_json_field(row["target_muscles"])
    avoid = _parse_json_field(row["avoid_muscles"])

    console.print(
        Panel(
            f"[bold]{row['name']}[/bold]\n"
            f"[dim]{row['description']}[/dim]\n\n"
            f"Goal: [green]{row['goal']}[/green]\n"
            f"Duration: [yellow]{row['duration_minutes']} min[/yellow]\n"
            f"Intensity: [magenta]{row['intensity_level']}[/magenta]\n"
            f"Target: [cyan]{', '.join(target)}[/cyan]\n"
            f"Avoid: [red]{', '.join(avoid) if avoid else 'None'}[/red]\n\n"
            f"Configuration:\n"
            f"  Block A: {row['block_a_rounds']} rounds, {row['block_a_rest_seconds']}s rest\n"
            f"  Accessory: {row['accessory_sets']} sets x {row['accessory_reps']} reps\n"
            f"  Block B: {row['block_b_finishers']} finishers",
            title="Workout Preset",
            border_style="green",
        )
    )


@app.command()
def build(
    goal: str = typer.Option("strength", "--goal", "-g", help="Training goal"),
    target: str = typer.Option(
        ..., "--target", "-t", help="Target muscles (comma-separated)"
    ),
    avoid: Optional[str] = typer.Option(None, "--avoid", "-a", help="Muscles to avoid"),
    intensity: str = typer.Option(
        "medium", "--intensity", "-i", help="low, medium, high"
    ),
    equipment: Optional[str] = typer.Option(
        None, "--equipment", "-e", help="Equipment filter"
    ),
) -> None:
    """Build a custom workout based on criteria."""
    target_muscles = [m.strip() for m in target.split(",")]
    avoid_muscles = [m.strip() for m in avoid.split(",")] if avoid else []

    # Validate muscle groups
    _validate_muscle_groups(target_muscles)
    if avoid_muscles:
        _validate_muscle_groups(avoid_muscles)

    with get_connection() as conn:
        cursor = conn.cursor()

        # Find exercises targeting primary muscles
        placeholders = ",".join(["?"] * len(target_muscles))
        query = f"""
            SELECT DISTINCT
                e.id,
                e.name,
                e.category,
                e.weight_type,
                ed.movement_pattern,
                COUNT(DISTINCT mg.name) as muscle_matches
            FROM exercises e
            JOIN exercise_muscles em ON e.id = em.exercise_id
            JOIN muscle_groups mg ON em.muscle_group_id = mg.id
            LEFT JOIN exercise_dictionary ed ON e.name = ed.canonical_name
            WHERE mg.name IN ({placeholders})
            AND em.emphasis = 'primary'
        """

        if avoid_muscles:
            avoid_placeholders = ",".join(["?"] * len(avoid_muscles))
            query += f"""
                AND e.id NOT IN (
                    SELECT exercise_id FROM exercise_muscles em2
                    JOIN muscle_groups mg2 ON em2.muscle_group_id = mg2.id
                    WHERE mg2.name IN ({avoid_placeholders})
                )
            """

        query += """
            GROUP BY e.id
            ORDER BY muscle_matches DESC, e.category, e.name
            LIMIT ?
        """

        params: list = target_muscles + avoid_muscles
        params.append(EXERCISE_QUERY_LIMIT)
        cursor.execute(query, params)
        exercises = cursor.fetchall()

    if not exercises:
        console.print("[yellow]No exercises match your criteria[/yellow]")
        return

    # Display workout
    console.print(
        Panel(
            f"Goal: [green]{goal}[/green]\n"
            f"Target: [cyan]{', '.join(target_muscles)}[/cyan]\n"
            f"Intensity: [magenta]{intensity}[/magenta]",
            title="Generated Workout",
            border_style="green",
        )
    )

    # Block A - Main exercises
    table = Table(title="Block A (Circuit)")
    table.add_column("Exercise", style="cyan")
    table.add_column("Category", style="green")
    table.add_column("Pattern", style="yellow")
    table.add_column("Match", style="dim")

    block_a = [
        e for e in exercises if e["category"] in [CATEGORY_BALLISTIC, CATEGORY_GRIND]
    ][:BLOCK_A_LIMIT]
    for ex in block_a:
        table.add_row(
            ex["name"],
            ex["category"],
            ex["movement_pattern"] or "",
            str(ex["muscle_matches"]),
        )

    console.print(table)

    # Accessory
    accessory = [e for e in exercises if e["category"] == CATEGORY_ACCESSORY][
        :ACCESSORY_LIMIT
    ]
    if accessory:
        console.print(f"\n[bold]Accessory:[/bold] {accessory[0]['name']}")

    # Block B - Finishers
    finishers = [
        e for e in exercises if e["category"] in [CATEGORY_CONDITIONING, CATEGORY_GRIND]
    ][:FINISHER_LIMIT]
    if finishers:
        console.print("\n[bold]Block B Finishers:[/bold]")
        for i, f in enumerate(finishers, 1):
            console.print(f"  {chr(64 + i)}: {f['name']}")


@app.command()
def cycle(
    name: str = typer.Argument(..., help="Cycle name"),
    weeks: int = typer.Option(4, "--weeks", "-w", help="Number of weeks"),
    goal: str = typer.Option("strength", "--goal", "-g", help="Primary goal"),
) -> None:
    """Create a new training cycle."""
    with get_transaction() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO training_cycles (name, duration_weeks, goal, cycle_type, status)
            VALUES (?, ?, ?, 'mesocycle', 'active')
        """,
            (name, weeks, goal),
        )

        cycle_id = cursor.lastrowid

        # Create weeks using batch insert for better performance
        weeks_data = [(cycle_id, i, goal) for i in range(1, weeks + 1)]
        cursor.executemany(
            """
            INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id)
            VALUES (?, ?, ?, 1)
            """,
            weeks_data,
        )

    console.print(f"[green]Created cycle:[/green] {name}")
    console.print(f"  Duration: {weeks} weeks")
    console.print(f"  Goal: {goal}")
    console.print(f"  ID: {cycle_id}")


@app.command()
def cycles(
    status: Optional[str] = typer.Option(
        None, "--status", "-s", help="Filter by status"
    ),
) -> None:
    """List training cycles."""
    with get_connection() as conn:
        cursor = conn.cursor()

        query = "SELECT * FROM training_cycles"
        if status:
            query += " WHERE status = ?"
            cursor.execute(query, (status,))
        else:
            cursor.execute(query)

        rows = cursor.fetchall()

    table = Table(title="Training Cycles")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Weeks", style="yellow")
    table.add_column("Goal", style="magenta")
    table.add_column("Status", style="blue")

    for row in rows:
        status_color = {
            "active": "green",
            "planned": "yellow",
            "completed": "dim",
            "cancelled": "red",
        }.get(row["status"], "white")

        table.add_row(
            row["name"],
            row["cycle_type"],
            str(row["duration_weeks"]),
            row["goal"],
            f"[{status_color}]{row['status']}[/{status_color}]",
        )

    console.print(table)


if __name__ == "__main__":
    app()
