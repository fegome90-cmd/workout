"""Generator for Block B (finishers)."""

from scripts.cli.models.enums import Emphasis
from scripts.cli.models.session import Block, Exercise


def generate_block_b(
    emphasis: Emphasis,
    single_weight: int,
    heavy_weight: int,
) -> Block:
    """Generate Block B (finishers) based on emphasis.

    Args:
        emphasis: Primary emphasis for the session
        single_weight: Weight for single kettlebell work
        heavy_weight: Heavy weight for squats/marches

    Returns:
        Block with 3 finisher exercises
    """
    finishers = _get_finishers(emphasis, single_weight, heavy_weight)

    exercises = tuple(
        Exercise(
            name=f["name"],
            reps=0,
            sets=1,
            load_kg=f.get("load_kg"),
            notes=f["notes"],
        )
        for f in finishers
    )

    return Block(
        name="Block B: Finishers",
        block_type="finisher",
        exercises=exercises,
        rounds=1,
        rest_seconds=90,
    )


def _get_finishers(
    emphasis: Emphasis,
    single_weight: int,
    heavy_weight: int,
) -> list[dict]:
    """Get finisher definitions for emphasis."""

    if emphasis == Emphasis.LEGS:
        return [
            {
                "name": "A: Legs - Front Rack Reverse Lunges",
                "load_kg": single_weight,
                "notes": f"{single_weight}kg - 6 por lado (12 total reps)",
            },
            {
                "name": "B: Core - Ring Body Saw",
                "load_kg": None,
                "notes": "BW / anillas - 3-4 x 8-12",
            },
            {
                "name": "C: Legs - Goblet Squats",
                "load_kg": heavy_weight,
                "notes": f"{heavy_weight}kg - 20 total reps",
            },
        ]

    if emphasis == Emphasis.PULLUPS:
        return [
            {
                "name": "A: Pull - Pull-up Top Hold / Scap Pull-up",
                "load_kg": None,
                "notes": "BW - 4 x 10-20s o 4 x 5-8",
            },
            {
                "name": "B: Pull - Front Rack Row o Ring Row",
                "load_kg": single_weight,
                "notes": f"{single_weight}kg - 4 x 6-10 con pausa",
            },
            {
                "name": "C: Core - Suitcase March",
                "load_kg": heavy_weight,
                "notes": f"{heavy_weight}kg - 30-40 pasos por lado",
            },
        ]

    if emphasis == Emphasis.DIPS:
        return [
            {
                "name": "A: Press - Kneeling Press",
                "load_kg": single_weight,
                "notes": f"{single_weight}kg - 8 por lado (16 total reps)",
            },
            {
                "name": "B: Press - Ring Push-ups o Soporte",
                "load_kg": None,
                "notes": "BW / anillas - 3-4 x 8-12 o 3-4 x 15-25s",
            },
            {
                "name": "C: Legs - Goblet Squats",
                "load_kg": heavy_weight,
                "notes": f"{heavy_weight}kg - 20 total reps",
            },
        ]

    # Default: CORE
    return [
        {
            "name": "A: Core - Ring Body Saw",
            "load_kg": None,
            "notes": "BW / anillas - 4 x 8-12",
        },
        {
            "name": "B: Core - Hollow Hold",
            "load_kg": None,
            "notes": "BW - 4 x 20-40s",
        },
        {
            "name": "C: Core - Front Rack March",
            "load_kg": heavy_weight,
            "notes": f"{heavy_weight}kg - 30-40 pasos por lado",
        },
    ]
