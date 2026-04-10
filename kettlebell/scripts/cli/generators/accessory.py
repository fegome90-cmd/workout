"""Generator for Accessory block."""

import sqlite3

from scripts.cli.models.enums import Emphasis
from scripts.cli.models.session import Block, Exercise
from scripts.db.crud import get_random_exercise_by_pattern

# Accessory exercises by emphasis
# NOTE: Accessory should NOT duplicate Block B finishers
ACCESSORY_TEMPLATES: dict[Emphasis, tuple[str, str]] = {
    Emphasis.LEGS: ("pull", "5 x 4-6 o 25-30 reps totales"),
    Emphasis.PULLUPS: ("press_horizontal", "5 x 5-8 o 25-40 reps totales"),
    Emphasis.DIPS: ("pull", "5 x 4-6 o 25-30 reps totales"),
    Emphasis.CORE: ("pull", "5 x 4-6 o 25-30 reps totales"),
}


def generate_accessory(conn: sqlite3.Connection, emphasis: Emphasis) -> Block:
    """Generate Accessory block.

    Args:
        emphasis: Primary emphasis for the session

    Returns:
        Block with single accessory exercise
    """
    pattern, scheme = ACCESSORY_TEMPLATES[emphasis]
    
    ex = get_random_exercise_by_pattern(conn, pattern)
    name = str(ex.get("canonical_name", f"Accessory {pattern.capitalize()}")) if ex else f"Accessory {pattern.capitalize()}"

    return Block(
        name="Accessory Exercise",
        block_type="accessory",
        exercises=(
            Exercise(
                name=name,
                reps=0,  # Variable, indicated in notes
                sets=1,
                notes=scheme,
            ),
        ),
        rounds=1,
        rest_seconds=60,
    )
