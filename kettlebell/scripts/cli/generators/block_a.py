"""Generator for Block A (main circuit)."""

import sqlite3
from collections.abc import Mapping

from scripts.cli.models.enums import DayType
from scripts.cli.models.session import Block, Exercise
from scripts.db.crud import get_random_exercise_by_pattern

# Default reps per position (Hinge, Pull, Press, Squat) by DayType
DAY_TYPE_REPS: Mapping[DayType, tuple[int, int, int, int]] = {
    DayType.PRACTICE: (5, 5, 5, 5),
    DayType.STRENGTH: (5, 5, 5, 5),
    DayType.STRENGTH_ENDURANCE: (6, 6, 6, 6),
    DayType.WORK_CAPACITY: (10, 6, 5, 5),
    DayType.DAILY_WORK: (5, 5, 5, 5),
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
    conn: sqlite3.Connection,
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
    reps_tuple = DAY_TYPE_REPS.get(day_type, (5, 5, 5, 5))
    patterns = ["hinge", "pull", "press_vertical", "squat"]
    exercises = []

    for idx, pattern in enumerate(patterns):
        ex_data = get_random_exercise_by_pattern(conn, pattern, "kettlebell_double")
        if not ex_data:
            ex_data = get_random_exercise_by_pattern(conn, pattern)
        
        name = ex_data["canonical_name"] if ex_data else f"Fallback {pattern.capitalize()}"
        reps = reps_tuple[idx]
        
        exercises.append(
            Exercise(name=name, reps=reps, sets=1, load_kg=pair_weight)
        )

    exercises_tuple = tuple(exercises)

    return Block(
        name="Block A: Circuit",
        block_type="main",
        exercises=exercises_tuple,
        rounds=rounds if rounds is not None else DEFAULT_ROUNDS[day_type],
        rest_seconds=rest_seconds if rest_seconds is not None else DEFAULT_REST[day_type],
    )


def get_defaults(day_type: DayType) -> tuple[int, int]:
    """Get default rounds and rest for a day type.

    Returns:
        Tuple of (rounds, rest_seconds)
    """
    return DEFAULT_ROUNDS[day_type], DEFAULT_REST[day_type]
