"""Generator for Block B (finishers)."""

import sqlite3
from typing import Any, assert_never

from scripts.cli.models.enums import Emphasis
from scripts.cli.models.session import Block, Exercise
from scripts.db.crud import get_random_exercise_by_pattern


def generate_block_b(
    conn: sqlite3.Connection,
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
    finishers = _get_finishers(conn, emphasis, single_weight, heavy_weight)

    exercises = tuple(
        Exercise(
            name=str(f["name"]),
            reps=0,
            sets=1,
            load_kg=int(f["load_kg"]) if f.get("load_kg") is not None else None,
            notes=str(f["notes"]),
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
    conn: sqlite3.Connection,
    emphasis: Emphasis,
    single_weight: int,
    heavy_weight: int,
) -> list[dict[str, Any]]:
    """Get finisher definitions by pulling dynamic exercises from DB."""
    
    def fetch_fallback(pattern: str, fallback_name: str) -> str:
        ex = get_random_exercise_by_pattern(conn, pattern)
        return str(ex.get("canonical_name", fallback_name)) if ex else fallback_name

    match emphasis:
        case Emphasis.LEGS:
            return [
                {
                    "name": f"A: Legs - {fetch_fallback('squat', 'Squat variant')}",
                    "load_kg": single_weight,
                    "notes": f"{single_weight}kg - 6 por lado (12 total reps)",
                },
                {
                    "name": f"B: Core - {fetch_fallback('core_stability', 'Core variant')}",
                    "load_kg": None,
                    "notes": "BW / anillas - 3-4 x 8-12",
                },
                {
                    "name": f"C: Legs Heavy - {fetch_fallback('squat', 'Squat variant')}",
                    "load_kg": heavy_weight,
                    "notes": f"{heavy_weight}kg - 20 total reps",
                },
            ]
        case Emphasis.PULLUPS:
            return [
                {
                    "name": f"A: Pull - {fetch_fallback('pull', 'Pull variant')}",
                    "load_kg": None,
                    "notes": "BW / anillas - 4 x 5-8 o 25-40 reps totales",
                },
                {
                    "name": f"B: Core - {fetch_fallback('core_stability', 'Core variant')}",
                    "load_kg": single_weight,
                    "notes": f"Anti-rotación - {single_weight}kg 3-4 x 20-30s por lado",
                },
                {
                    "name": f"C: MetCon - {fetch_fallback('conditioning', 'Conditioning variant')}",
                    "load_kg": heavy_weight,
                    "notes": f"Escalera paralela 10→1 con {heavy_weight}kg",
                },
            ]
        case Emphasis.DIPS:
            return [
                {
                    "name": f"A: Push - {fetch_fallback('press_horizontal', 'Press variant')}",
                    "load_kg": None,
                    "notes": "BW / anillas - 4 x 6-10 o 24-40 reps totales",
                },
                {
                    "name": f"B: Core - {fetch_fallback('core_stability', 'Core variant')}",
                    "load_kg": None,
                    "notes": "Anti-extensión - 4 x 6-10 rollout o 20-40s hold",
                },
                {
                    "name": f"C: MetCon - {fetch_fallback('conditioning', 'Conditioning variant')}",
                    "load_kg": single_weight,
                    "notes": f"Escalera paralela 10→1 con {single_weight}kg",
                },
            ]
        case Emphasis.CORE:
            return [
                {
                    "name": f"A: Core - {fetch_fallback('core_stability', 'Core variant')}",
                    "load_kg": single_weight,
                    "notes": f"Plano sagital - {single_weight}kg, 4 x 6 por lado",
                },
                {
                    "name": f"B: Core - {fetch_fallback('anti_rotation', 'Anti-rotation variant')}",
                    "load_kg": single_weight,
                    "notes": f"Plano transverso - {single_weight}kg, 4 x 20-30s por lado",
                },
                {
                    "name": f"C: Core - {fetch_fallback('carry', 'Carry variant')}",
                    "load_kg": heavy_weight,
                    "notes": f"Plano frontal / anti-flexión - {heavy_weight}kg, 4 x 20 pasos",
                },
            ]
        case _:
            assert_never(emphasis)
