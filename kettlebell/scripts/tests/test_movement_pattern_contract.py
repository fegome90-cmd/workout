"""
Movement pattern vocabulary contract test.

Verifies that the authoritative path (integrate_reddit_data.py → map_movement_pattern)
emits only values from the schema CHECK constraint, and never emits legacy values.

This test protects against vocabulary drift between the active integration path
and the schema. If this test fails, DO NOT change the test — fix the mapping.
"""

import sqlite3
import sys
from pathlib import Path

# Ensure integration script is importable
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "training_data"))
from integrate_reddit_data import map_movement_pattern

# Authoritative vocabulary from schema CHECK constraint
SCHEMA_VOCABULARY = frozenset(
    {
        "hinge",
        "press_vertical",
        "press_horizontal",
        "squat",
        "pull",
        "carry",
        "rotation",
        "core_stability",
        "conditioning",
        "odd_object",
        "complex_mixed",
        "unknown",
    }
)

# Legacy values from exercise_normalizer.MOVEMENT_PATTERN_MAP
# These must NEVER appear in active integration output
LEGACY_VOCABULARY = frozenset(
    {
        "press",  # schema has press_vertical / press_horizontal
        "push",  # schema has press_horizontal
        "core",  # schema has core_stability
        "cardio",  # schema has conditioning / carry
        "mixed",  # schema has complex_mixed
    }
)

# Sample exercises covering all return paths in map_movement_pattern
TEST_EXERCISES = [
    # hinge path
    ("swing", "hinge"),
    ("snatch", "hinge"),
    ("clean", "hinge"),
    ("deadlift", "hinge"),
    ("rdl", "hinge"),
    ("goodmorning", "hinge"),
    ("bu clean", "hinge"),
    ("bottoms up clean", "hinge"),
    # press_vertical path
    ("press", "press_vertical"),
    ("strict press", "press_vertical"),
    ("jerk", "press_vertical"),
    ("push press", "press_vertical"),
    ("dip", "press_vertical"),
    ("bu press", "press_vertical"),
    ("bottoms up press", "press_vertical"),
    ("one arm press", "press_vertical"),
    ("floor press", "press_vertical"),  # floor press = vertical press while lying down
    # press_horizontal path
    ("push up", "press_horizontal"),
    ("push-up", "press_horizontal"),
    ("oapu", "press_horizontal"),
    ("one arm push up", "press_horizontal"),
    ("bench press", "press_horizontal"),
    # pull path
    ("row", "pull"),
    ("pull up", "pull"),
    ("chin up", "pull"),
    ("renegade row", "pull"),
    ("shrug", "pull"),
    # squat path
    ("squat", "squat"),
    ("front squat", "squat"),
    ("lunge", "squat"),
    ("cossack", "squat"),
    # core_stability path
    ("plank", "core_stability"),
    ("halo", "core_stability"),
    ("tricep extension", "press_vertical"),  # semantically_sound: pressing isolation movement
    ("ab rollout", "core_stability"),
    # carry path
    ("farmers carry", "carry"),
    ("suitcase march", "carry"),
    # rotation path
    ("windmill", "rotation"),
    ("russian twist", "rotation"),
    # complex_mixed path
    ("clean and press", "complex_mixed"),
    ("clean & press", "complex_mixed"),
    ("turkish get-up", "complex_mixed"),
    ("tgu", "complex_mixed"),
    # unknown path
    ("wibble wobble", "unknown"),
    ("something completely new", "unknown"),
]


def test_all_emitted_values_in_schema_vocab():
    """Every value emitted by map_movement_pattern must be in the schema CHECK constraint."""
    for exercise_name, expected in TEST_EXERCISES:
        result = map_movement_pattern(exercise_name)
        assert result in SCHEMA_VOCABULARY, (
            f"VOCAB VIOLATION: '{exercise_name}' → '{result}' "
            f"is NOT in schema CHECK constraint {sorted(SCHEMA_VOCABULARY)}"
        )


def test_no_legacy_values_emitted():
    """map_movement_pattern must NEVER emit legacy vocabulary values."""
    for exercise_name, _ in TEST_EXERCISES:
        result = map_movement_pattern(exercise_name)
        assert result not in LEGACY_VOCABULARY, (
            f"LEGACY VIOLATION: '{exercise_name}' → '{result}' "
            f"is a legacy value. Expected schema-compliant value."
        )


def test_expected_mappings():
    """Each test exercise maps to its expected value."""
    for exercise_name, expected in TEST_EXERCISES:
        result = map_movement_pattern(exercise_name)
        assert result == expected, (
            f"MAPPING MISMATCH: '{exercise_name}' → '{result}' (expected '{expected}')"
        )


def test_schema_accepts_all_emitted_values(tmp_path: Path):
    """All emitted values must be insertable into extracted_exercises CHECK constraint."""
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(str(db_path))

    # Create minimal table with same CHECK constraint
    conn.execute("""
        CREATE TABLE extracted_exercises (
            movement_pattern TEXT CHECK(movement_pattern IN (
                'hinge', 'press_vertical', 'press_horizontal', 'squat', 'pull',
                'carry', 'rotation', 'core_stability', 'conditioning',
                'odd_object', 'complex_mixed', 'unknown'
            ))
        )
    """)

    for exercise_name, expected in TEST_EXERCISES:
        result = map_movement_pattern(exercise_name)
        try:
            conn.execute(
                "INSERT INTO extracted_exercises (movement_pattern) VALUES (?)",
                (result,),
            )
        except sqlite3.IntegrityError:
            raise AssertionError(
                f"SCHEMA REJECTION: '{exercise_name}' → '{result}' rejected by CHECK constraint"
            ) from None

    conn.close()


if __name__ == "__main__":
    import pytest

    pytest.main([__file__, "-v"])
