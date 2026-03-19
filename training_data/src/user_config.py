"""
User config loader for the training_data CLI.

Loads config/user.json, validates against config/user.schema.json,
and exposes typed accessor functions for CLI consumption.

Usage:
    from src.user_config import load_user_config, get_schedule, get_day_config

    config = load_user_config()
    schedule = get_schedule()
    day = get_day_config("libre_2")
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

_PROJECT_ROOT = Path(__file__).parent.parent
_USER_JSON = _PROJECT_ROOT / "config" / "user.json"
_SCHEMA_JSON = _PROJECT_ROOT / "config" / "user.schema.json"

# ---------------------------------------------------------------------------
# Singleton cache
# ---------------------------------------------------------------------------

_cache: dict[str, Any] | None = None


def load_user_config(
    path: Path | str | None = None,
    *,
    validate: bool = True,
) -> dict[str, Any]:
    """
    Load and optionally validate user.json.

    Returns a cached dict on subsequent calls (singleton).
    Pass `validate=False` to skip schema validation.
    Pass `path` to load from a different location (testing).
    """
    global _cache

    if _cache is not None and path is None:
        return _cache

    user_path = Path(path) if path else _USER_JSON

    with open(user_path, encoding="utf-8") as f:
        data: dict[str, Any] = json.load(f)

    if validate:
        _validate_against_schema(data, user_path)

    if path is None:
        _cache = data

    # Build day index for O(1) lookup
    data["_day_index"] = {
        entry["day_label"]: entry
        for entry in data.get("schedule", {}).get("shift_rotation", [])
    }

    return data


def _validate_against_schema(data: dict[str, Any], user_path: Path) -> None:
    """Validate data against user.schema.json. Raises on mismatch."""
    try:
        from jsonschema import ValidationError, validate
    except ImportError:
        logger.warning("jsonschema not installed — skipping config validation")
        return

    if not _SCHEMA_JSON.exists():
        logger.warning(
            "Schema file not found at %s — skipping validation", _SCHEMA_JSON
        )
        return

    with open(_SCHEMA_JSON, encoding="utf-8") as f:
        schema = json.load(f)

    try:
        validate(instance=data, schema=schema)
    except ValidationError as e:
        path_str = ".".join(str(p) for p in e.absolute_path)
        raise ValueError(f"Config validation failed at {path_str}: {e.message}") from e


# ---------------------------------------------------------------------------
# Section accessors
# ---------------------------------------------------------------------------


def get_schedule() -> dict[str, Any]:
    """Return the full schedule section."""
    return load_user_config()["schedule"]


def get_day_config(label: str) -> dict[str, Any]:
    """
    Return the shift_rotation entry for a given day_label.
    O(1) lookup via pre-built index.

    Raises ValueError if label not found.
    """
    config = load_user_config()
    index = config.get("_day_index", {})
    if label in index:
        return index[label]
    valid = list(index.keys())
    raise ValueError(f"Unknown day label: '{label}'. Valid labels: {valid}")


def get_equipment() -> dict[str, Any]:
    """Return the equipment section."""
    return load_user_config()["equipment"]


def get_health() -> dict[str, Any]:
    """Return the health section."""
    return load_user_config()["health"]


def get_cli_defaults() -> dict[str, Any]:
    """Return the cli_defaults section."""
    return load_user_config()["cli_defaults"]


def get_profile() -> dict[str, Any]:
    """Return the profile section."""
    return load_user_config()["profile"]


def get_training_preferences() -> dict[str, Any]:
    """Return the training_preferences section."""
    return load_user_config()["training_preferences"]


def get_experience() -> dict[str, Any]:
    """Return the experience section."""
    return load_user_config()["experience"]


def get_progression() -> dict[str, Any]:
    """Return the progression section."""
    return load_user_config()["progression"]


# ---------------------------------------------------------------------------
# Derived helpers
# ---------------------------------------------------------------------------


def is_training_day(label: str) -> bool:
    """Check if a day label is a training day."""
    return get_day_config(label)["train"]


def get_rpe_cap(label: str) -> int:
    """Get the RPE cap for a given day label."""
    return get_day_config(label)["rpe_cap"]


def get_available_weights(exercise_type: str = "singles") -> list[float]:
    """
    Get available KB weights.

    exercise_type: 'singles' or 'doubles'
    """
    kb = get_equipment()["kettlebells"]
    key = f"{exercise_type}_kg"
    if key not in kb:
        raise ValueError(f"Unknown exercise_type: '{exercise_type}'")
    return kb[key]


def get_safe_patterns(area: str | None = None) -> list[str]:
    """Get safe movement patterns. Optionally filter by injury area."""
    injuries = get_health().get("injuries", [])
    if area:
        injuries = [i for i in injuries if i.get("area") == area]
    patterns: list[str] = []
    for injury in injuries:
        patterns.extend(injury.get("safe_patterns", []))
    return patterns


def get_avoid_patterns(area: str | None = None) -> list[str]:
    """Get patterns to avoid. Optionally filter by injury area."""
    injuries = get_health().get("injuries", [])
    if area:
        injuries = [i for i in injuries if i.get("area") == area]
    patterns: list[str] = []
    for injury in injuries:
        patterns.extend(injury.get("avoid_patterns", []))
    return patterns


def reset_cache() -> None:
    """Reset the singleton cache. Primarily for testing."""
    global _cache
    _cache = None
