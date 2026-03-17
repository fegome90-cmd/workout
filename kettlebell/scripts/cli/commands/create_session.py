"""Command to create a new workout session."""

from pathlib import Path
from typing import Annotated

import typer

from scripts.cli.models.enums import DayType, Emphasis
from scripts.cli.generators.session_builder import build_session
from scripts.cli.templates.markdown import render_session_markdown, slugify


# Maximum allowed title length to prevent abuse
MAX_TITLE_LENGTH = 100


def _validate_title(title: str) -> str:
    """Validate title for security concerns.
    
    Raises:
        ValueError: If title contains path traversal or is too long.
    """
    if len(title) > MAX_TITLE_LENGTH:
        raise ValueError(f"Title too long: max {MAX_TITLE_LENGTH} characters")
    if ".." in title or "/" in title or "\\" in title:
        raise ValueError("Title cannot contain path separators")
    return title


def create_session(
    title: Annotated[
        str,
        typer.Argument(help="Título visible de la rutina."),
    ],
    day_type: Annotated[
        DayType,
        typer.Option("--day-type", "-d", help="Tipo de sesión."),
    ] = DayType.PRACTICE,
    emphasis: Annotated[
        Emphasis,
        typer.Option("--emphasis", "-e", help="Sesgo principal del día."),
    ] = Emphasis.LEGS,
    pair_weight: Annotated[
        int,
        typer.Option("--pair-weight", help="Peso por kettlebell en Block A.", min=4),
    ] = 20,
    single_weight: Annotated[
        int,
        typer.Option("--single-weight", help="Peso single para finishers.", min=8),
    ] = 24,
    heavy_weight: Annotated[
        int,
        typer.Option("--heavy-weight", help="Peso heavy para squats/marches.", min=12),
    ] = 32,
    rounds: Annotated[
        int | None,
        typer.Option("--rounds", help="Sobrescribe rondas por defecto."),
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
        bool,
        typer.Option("--overwrite", help="Sobrescribe si el archivo ya existe."),
    ] = False,
) -> None:
    """Crea una rutina con la estructura del redditor.

    Block A (circuito) + Accessory Exercise + Block B (finishers).
    """
    # Validate title for security
    try:
        title = _validate_title(title)
    except ValueError as e:
        typer.secho(f"Error en título: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    # Generate session
    try:
        session = build_session(
            title=title,
            day_type=day_type,
            emphasis=emphasis,
            pair_weight=pair_weight,
            single_weight=single_weight,
            heavy_weight=heavy_weight,
            rounds=rounds,
            rest_seconds=rest_seconds,
        )
    except ValueError as e:
        typer.secho(f"Error de validación: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    except Exception as e:
        typer.secho(f"Error inesperado: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    # Render markdown
    markdown = render_session_markdown(session)

    # Determine output path
    if output is None:
        output = Path(f"{slugify(title)}.md")

    # Check if exists
    if output.exists() and not overwrite:
        typer.secho(
            f"El archivo ya existe: {output}. Usa --overwrite para reemplazarlo.",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(code=1)

    # Write file
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding="utf-8")

    typer.secho(f"✅ Rutina creada: {output}", fg=typer.colors.GREEN)
    typer.secho(
        f"   Block A: {session.block_a.rounds} rondas x {len(session.block_a.exercises)} ejercicios",
        fg=typer.colors.BLUE,
    )
    typer.secho(
        f"   Total: {session.total_volume()} reps",
        fg=typer.colors.BLUE,
    )
