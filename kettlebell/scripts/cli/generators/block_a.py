"""Generator for Block A (main circuit)."""

from scripts.cli.models.enums import DayType
from scripts.cli.models.session import Block, Exercise

# Mapping of DayType to Block A exercises (name, reps)
BLOCK_A_TEMPLATES: dict[DayType, list[tuple[str, int]]] = {
    DayType.PRACTICE: [
        ("Swings", 5),
        ("Half Snatches", 5),
        ("Strict Press", 5),
        ("Cleans", 5),
    ],
    DayType.STRENGTH: [
        ("Snatches", 5),
        ("Strict Press", 5),
        ("Cleans", 5),
        ("Front Squats", 5),
    ],
    DayType.STRENGTH_ENDURANCE: [
        ("Swings", 6),
        ("Half Snatches", 6),
        ("Strict Press", 6),
        ("Front Squats", 6),
    ],
    DayType.WORK_CAPACITY: [
        ("Swings", 10),
        ("Cleans", 5),
        ("Push Press", 5),
        ("Front Squats", 5),
    ],
    DayType.DAILY_WORK: [
        ("Dead Cleans", 5),
        ("Strict Press", 5),
        ("Front Squats", 5),
        ("Swings", 5),
    ],
}

# Default rounds by day type
DEFAULT_ROUNDS: dict[DayType, int] = {
    DayType.PRACTICE: 5,
    DayType.STRENGTH: 5,
    DayType.STRENGTH_ENDURANCE: 5,
    DayType.WORK_CAPACITY: 6,
    DayType.DAILY_WORK: 5,
}

# Default rest between rounds (seconds)
DEFAULT_REST: dict[DayType, int] = {
    DayType.PRACTICE: 120,
    DayType.STRENGTH: 120,
    DayType.STRENGTH_ENDURANCE: 90,
    DayType.WORK_CAPACITY: 90,
    DayType.DAILY_WORK: 120,
}


def generate_block_a(
    day_type: DayType,
    pair_weight: int,
    rounds: int | None = None,
    rest_seconds: int | None = None,
) -> Block:
    """Generate Block A (main circuit).

    Args:
        day_type: Type of training day
        pair_weight: Weight for double kettlebell work
        rounds: Override default rounds
        rest_seconds: Override default rest

    Returns:
        Block with 4 exercises

    Raises:
        ValueError: If day_type has no template defined.
    """
    template = BLOCK_A_TEMPLATES.get(day_type)
    if template is None:
        raise ValueError(f"No template defined for day_type: {day_type}")
    exercises = tuple(
        Exercise(name=name, reps=reps, sets=1, load_kg=pair_weight)
        for name, reps in template
    )

    return Block(
        name="Block A: Circuit",
        block_type="main",
        exercises=exercises,
        rounds=rounds if rounds is not None else DEFAULT_ROUNDS[day_type],
        rest_seconds=rest_seconds if rest_seconds is not None else DEFAULT_REST[day_type],
    )


def get_defaults(day_type: DayType) -> tuple[int, int]:
    """Get default rounds and rest for a day type.

    Returns:
        Tuple of (rounds, rest_seconds)
    """
    return DEFAULT_ROUNDS[day_type], DEFAULT_REST[day_type]
