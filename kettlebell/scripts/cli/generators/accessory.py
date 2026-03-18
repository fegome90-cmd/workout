"""Generator for Accessory block."""

from scripts.cli.models.enums import Emphasis
from scripts.cli.models.session import Block, Exercise

# Accessory exercises by emphasis
# NOTE: Accessory should NOT duplicate Block B finishers
ACCESSORY_TEMPLATES: dict[Emphasis, tuple[str, str]] = {
    Emphasis.LEGS: (
        "Pull-ups o Ring Rows",
        "5 x 4-6 o 25-30 reps totales",
    ),
    Emphasis.PULLUPS: (
        "Ring Dips o Push-ups",
        "5 x 5-8 o 25-40 reps totales",
    ),
    Emphasis.DIPS: (
        "Pull-ups o Chin-ups",
        "5 x 4-6 o 25-30 reps totales",
    ),
    Emphasis.CORE: (
        "Pull-ups o Ring Rows",
        "5 x 4-6 o 25-30 reps totales",
    ),
}


def generate_accessory(emphasis: Emphasis) -> Block:
    """Generate Accessory block.

    Args:
        emphasis: Primary emphasis for the session

    Returns:
        Block with single accessory exercise
    """
    name, scheme = ACCESSORY_TEMPLATES[emphasis]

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
