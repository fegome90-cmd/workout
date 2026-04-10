"""Entry point for kb CLI."""

from enum import Enum
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from scripts.cli.banner import VERSION, print_welcome
from scripts.cli.console import error

console = Console()


def _parse_enum[E: Enum](value: str, enum_class: type[E], field_name: str) -> E:
    """Parse string to enum with user-friendly error."""
    try:
        return enum_class(value.lower())
    except ValueError:
        console.print(f"[red]Error:[/red] {field_name} inválido: {value}")
        console.print(f"Valores válidos: {[e.value for e in enum_class]}")
        raise typer.Exit(code=1) from None


app = typer.Typer(
    help="CLI para generar rutinas con estructura estilo redditor.",
    add_completion=True,
)

# Session subcommands
session_app = typer.Typer(help="Gestión de sesiones de entrenamiento")
app.add_typer(session_app, name="session")

# Plan subcommands
plan_app = typer.Typer(help="Planificación de semanas de entrenamiento")
app.add_typer(plan_app, name="plan")


@app.callback(invoke_without_command=True)
def main_callback(ctx: typer.Context) -> None:
    """Show welcome screen when no subcommand is provided."""
    if ctx.invoked_subcommand is None:
        print_welcome(console)
        ctx.exit()


@session_app.command("create")
def session_create(
    title: Annotated[str, typer.Argument(help="Título visible de la rutina.")],
    day_type: Annotated[str, typer.Option("--day-type", "-d", help="Tipo de sesión.")] = "practice",
    emphasis: Annotated[
        str, typer.Option("--emphasis", "-e", help="Sesgo principal del día.")
    ] = "legs",
    pair_weight: Annotated[
        int, typer.Option("--pair-weight", help="Peso por kettlebell en Block A.")
    ] = 20,
    single_weight: Annotated[
        int, typer.Option("--single-weight", help="Peso single para finishers.")
    ] = 24,
    heavy_weight: Annotated[
        int, typer.Option("--heavy-weight", help="Peso heavy para squats/marches.")
    ] = 32,
    rounds: Annotated[
        int | None, typer.Option("--rounds", help="Sobrescribe rondas por defecto.")
    ] = None,
    rest_seconds: Annotated[
        int | None,
        typer.Option("--rest-seconds", help="Sobrescribe descanso por defecto."),
    ] = None,
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Archivo Markdown de salida."),
    ] = None,
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Sobrescribe si el archivo ya existe.")
    ] = False,
    vault: Annotated[
        bool, typer.Option("--vault", "-v", help="Usar formato Obsidian vault.")
    ] = False,
    vault_pos: Annotated[str, typer.Option("--vault-pos", help="Posición 'semana:dia'.")] = "1:1",
    preview: Annotated[
        bool,
        typer.Option("--preview", "-p", help="Mostrar vista previa sin guardar."),
    ] = False,
) -> None:
    """Crear una nueva sesión de entrenamiento."""
    # Convert string arguments to enums
    from scripts.cli.models.enums import DayType, Emphasis

    day_type_enum = _parse_enum(day_type, DayType, "Tipo de día")
    emphasis_enum = _parse_enum(emphasis, Emphasis, "Énfasis")

    # Call the create_session function with proper types
    from scripts.cli.commands.create_session import create_session as _create_session

    _create_session(
        title=title,
        day_type=day_type_enum,
        emphasis=emphasis_enum,
        pair_weight=pair_weight,
        single_weight=single_weight,
        heavy_weight=heavy_weight,
        rounds=rounds,
        rest_seconds=rest_seconds,
        output=output,
        overwrite=overwrite,
        vault=vault,
        vault_pos=vault_pos,
        preview=preview,
    )


@session_app.command("list")
def session_list(
    path: Annotated[Path, typer.Option("--path", "-p", help="Directorio a buscar.")] = Path("."),
    limit: Annotated[
        int,
        typer.Option("--limit", "-n", help="Número máximo de sesiones a mostrar."),
    ] = 10,
) -> None:
    """Listar sesiones guardadas."""
    # Validate directory
    if not path.exists() or not path.is_dir():
        error(f"Ruta inválida o no es directorio: {path}")
        raise typer.Exit(code=1)

    # Find markdown files
    md_files = list(path.glob("*.md"))[:limit]

    if not md_files:
        console.print("[yellow]No se encontraron sesiones.[/yellow]")
        return

    table = Table(title="Sesiones Guardadas")
    table.add_column("Archivo", style="cyan")
    table.add_column("Tamaño", justify="right", style="dim")

    for f in md_files:
        size = f.stat().st_size
        size_str = f"{size / 1024:.1f} KB" if size > 1024 else f"{size} B"
        table.add_row(f.name, size_str)

    console.print(table)
    console.print(f"\n[dim]Total: {len(md_files)} sesiones[/dim]")


@plan_app.command("week")
def plan_week(
    week_number: Annotated[int, typer.Argument(help="Número de semana.")] = 1,
    pair_weight: Annotated[
        int, typer.Option("--pair-weight", help="Peso por kettlebell en Block A.")
    ] = 20,
    single_weight: Annotated[
        int, typer.Option("--single-weight", help="Peso single para finishers.")
    ] = 24,
    heavy_weight: Annotated[
        int, typer.Option("--heavy-weight", help="Peso heavy para squats/marches.")
    ] = 32,
    output_dir: Annotated[
        Path, typer.Option("--output", "-o", help="Directorio de salida.")
    ] = Path("."),
    preview: Annotated[
        bool,
        typer.Option("--preview", "-p", help="Mostrar vista previa sin guardar."),
    ] = False,
) -> None:
    """Generar una semana completa de sesiones (4 días)."""
    from scripts.cli.generators.session_builder import build_session
    from scripts.cli.models.enums import DayType, Emphasis
    from scripts.cli.templates.obsidian_vault import render_vault_session

    # Define a simple week structure
    week_days = [
        (1, DayType.PRACTICE, Emphasis.LEGS),
        (2, DayType.PRACTICE, Emphasis.DIPS),
        (3, DayType.PRACTICE, Emphasis.PULLUPS),
        (4, DayType.PRACTICE, Emphasis.CORE),
    ]

    sessions = []

    for day_num, day_type, emphasis in week_days:
        session = build_session(
            title=f"Semana {week_number} - Día {day_num}",
            day_type=day_type,
            emphasis=emphasis,
            pair_weight=pair_weight,
            single_weight=single_weight,
            heavy_weight=heavy_weight,
        )
        sessions.append((day_num, session))

    # Show preview
    table = Table(title=f"📅 Semana {week_number}")
    table.add_column("Día", justify="right", style="cyan")
    table.add_column("Tipo", style="white")
    table.add_column("Énfasis", style="green")

    for day_num, session in sessions:
        table.add_row(
            str(day_num),
            session.day_type.value,
            session.emphasis.value,
        )

    console.print(table)

    if preview:
        console.print("\n[yellow]Vista previa - no se guardó ningún archivo.[/yellow]")
        return

    # Save sessions
    output_dir.mkdir(parents=True, exist_ok=True)

    for day_num, session in sessions:
        markdown = render_vault_session(session, week=week_number, day=day_num)
        filename = output_dir / f"semana{week_number}_dia{day_num}.md"
        filename.write_text(markdown, encoding="utf-8")
        console.print(f"[green]✓[/green] {filename}")

    console.print(f"\n[green]✅ Semana {week_number} creada con {len(sessions)} sesiones[/green]")


@app.command()
def version() -> None:
    """Mostrar versión del CLI."""
    console.print(f"[bold]kettlebell-tracker[/bold] v{VERSION}")


if __name__ == "__main__":
    app()
