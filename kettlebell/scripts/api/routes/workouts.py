"""Workouts router — exposes session generation via HTTP."""

import logging

from fastapi import APIRouter, HTTPException, Query

from scripts.cli.exceptions import WeightValidationError
from scripts.cli.generators.session_builder import build_session
from scripts.cli.models.enums import DayType, Emphasis

logger = logging.getLogger(__name__)

router = APIRouter()


def _block_to_dict(block, tag: str) -> dict:
    """Convert a Block domain model to a JSON-serialisable dict."""
    exercises_detail = " → ".join(ex.name for ex in block.exercises)
    reps_detail = " | ".join(f"{ex.reps}x{ex.sets}" for ex in block.exercises)
    detail = f"{exercises_detail}. {reps_detail}. {block.rounds} rondas. {block.rest_seconds}s rest."
    return {"name": block.name, "detail": detail, "tag": tag}


@router.get("/today")
def get_today_workout(
    day_type: DayType = DayType.DAILY_WORK,
    emphasis: Emphasis = Emphasis.PULLUPS,
    pair_weight: int = Query(default=16, ge=8, le=48),
    single_weight: int = Query(default=20, ge=8, le=48),
    heavy_weight: int = Query(default=24, ge=8, le=48),
) -> list[dict]:
    """Return today's workout as a list of WorkoutDay objects.

    All parameters are optional — sensible defaults are provided so the
    endpoint works out of the box without any query strings.
    """
    try:
        session = build_session(
            title="Workout of the Day",
            day_type=day_type,
            emphasis=emphasis,
            pair_weight=pair_weight,
            single_weight=single_weight,
            heavy_weight=heavy_weight,
        )
    except WeightValidationError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.exception("Failed to build workout session")
        raise HTTPException(status_code=503, detail="Service unavailable") from e

    # ValidSession guarantees all blocks are present
    work_list = [
        _block_to_dict(session.block_a, "HEAVY"),
        _block_to_dict(session.accessory, "MAIN"),
        _block_to_dict(session.block_b, "FINISHER"),
    ]

    workout_day = {
        "day": "Today",
        "label": f"{session.day_type.value.replace('_', ' ').title()} — {session.emphasis.value.title()}",
        "focus": f"Par: {session.pair_weight}kg | Single: {session.single_weight}kg | Heavy: {session.heavy_weight}kg",
        "mood": "Ready to work",
        "color": "var(--yellow)",
        "prep": [
            {"name": "Halo", "sets": "1", "reps": "5/lado", "note": "Solo movilidad."},
            {"name": "Prying Squat", "sets": "1", "reps": "5", "note": "Pausa abajo."},
        ],
        "work": work_list,
    }

    return [workout_day]
