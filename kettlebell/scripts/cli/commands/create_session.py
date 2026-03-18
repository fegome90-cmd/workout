"""Command to create a new workout session."""

from pathlib import Path
from typing import Annotated

import typer

from scripts.cli.console import (
    console,
    error,
    info,
    print_session_preview_table,
    print_session_summary,
    success,
)
from scripts.cli.exceptions import WeightValidationError
from scripts.cli.generators.session_builder import build_session
from scripts.cli.models.enums import DayType, Emphasis
from scripts.cli.templates.markdown import render_session_markdown, slugify
from scripts.cli.templates.obsidian_vault import render_vault_session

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
    vault: Annotated[
        bool,
        typer.Option(
            "--vault",
            "-v",
            help="Usar formato Obsidian vault completo (frontmatter, tablas, etc.).",
        ),
    ] = False,
    vault_pos: Annotated[
        str,
        typer.Option(
            "--vault-pos",
            help="Posición en el vault en formato 'semana:dia' (ej: '1:1').",
        ),
    ] = "1:1",
    preview: Annotated[
        bool,
        typer.Option("--preview", "-p", help="Mostrar vista previa sin guardar."),
    ] = False,
) -> None:
    """Crea una rutina con la estructura del redditor.

    Block A (circuito) + Accessory Exercise + Block B (finishers).
    """
    # Validate title for security
    try:
        title = _validate_title(title)
    except ValueError as e:
        error(f"Título inválido: {e}")
        raise typer.Exit(code=1) from e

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
    except WeightValidationError as e:
        error(str(e))
        raise typer.Exit(code=1) from e
    except ValueError as e:
        error(f"Validación: {e}")
        raise typer.Exit(code=1) from e
    except Exception as e:
        error(f"Error inesperado: {e}")
        raise typer.Exit(code=1) from e

    # Show preview table
    info(f"Generando sesión: {title}")
    console.print()
    console.print(print_session_preview_table(session))
    console.print()
    console.print(print_session_summary(session))
    console.print()

    # If preview mode, exit without saving
    if preview:
        info("Vista previa - no se guardó ningún archivo.")
        return

    # Render markdown
    if vault:
        try:
            parts = vault_pos.split(":")
            if len(parts) != 2:
                raise ValueError(
                    f"Formato esperado 'SEMANA:DIA', recibido: '{vault_pos}'"
                )
            week, day = int(parts[0]), int(parts[1])
        except ValueError as e:
            error(f"Formato de --vault-pos inválido: {e}")
            raise typer.Exit(code=1) from e
        markdown = render_vault_session(session, week=week, day=day)
    else:
        markdown = render_session_markdown(session)

    # Determine output path
    if output is None:
        output = Path(f"{slugify(title)}.md")

    # Check if exists
    if output.exists() and not overwrite:
        error(f"El archivo ya existe: {output}. Usa --overwrite para reemplazarlo.")
        raise typer.Exit(code=1)

    # Write file
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding="utf-8")

    success(f"Rutina creada: {output}")
    if session.block_a:
        info(
            f"Block A: {session.block_a.rounds} rondas × "
            f"{len(session.block_a.exercises)} ejercicios"
        )
    info(f"Total: {session.total_volume()} reps")
