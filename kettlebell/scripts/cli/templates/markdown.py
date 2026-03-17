"""Markdown template renderer for sessions."""

import re
from datetime import date
from scripts.cli.models.session import Session


def render_session_markdown(session: Session) -> str:
    """Render a session as Markdown.

    Args:
        session: Complete validated session

    Returns:
        Markdown formatted string

    Raises:
        ValueError: If session is not complete.
    """
    if not session.is_complete():
        raise ValueError("Cannot render incomplete session")

    block_a = session.block_a
    accessory = session.accessory
    block_b = session.block_b

    # Calculate Block A totals
    reps_per_round = sum(ex.reps for ex in block_a.exercises)
    total_block_a_reps = reps_per_round * block_a.rounds

    # Block A lines
    block_a_lines = "\n".join(
        f"- {ex.reps} {ex.name}" for ex in block_a.exercises
    )

    # Accessory lines
    accessory_ex = accessory.exercises[0]
    accessory_lines = f"- {accessory_ex.name}\n- {accessory_ex.notes}"

    # Block B lines
    block_b_lines = "\n".join(
        f"- **{ex.name}** — {ex.notes}"
        for ex in block_b.exercises
    )

    return f"""# {session.title}

## Meta
- Fecha: {date.today().isoformat()}
- Tipo: {session.day_type.value}
- Énfasis: {session.emphasis.value}
- Estructura: Block A + Accessory + Block B
- Carga principal Block A: 2x{session.pair_weight}kg
- Rondas: {block_a.rounds}
- Descanso entre rondas: {block_a.rest_seconds}s

## Block A: Circuit
{block_a_lines}

**X{block_a.rounds} = {total_block_a_reps} reps totales**

## Accessory Exercise
{accessory_lines}

## Block B: Finishers
{block_b_lines}

## Notas
- Mantén técnica limpia en todas las rondas.
- Si la calidad cae, baja carga o corta una ronda.
- Esto respeta la gramática del redditor: sesión full-body, accesorio simple y finishers por sesgo.
"""


def slugify(value: str) -> str:
    """Convert string to slug for filenames.

    Args:
        value: String to slugify

    Returns:
        Lowercase hyphenated string
    """
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return re.sub(r"-{2,}", "-", value).strip("-")
