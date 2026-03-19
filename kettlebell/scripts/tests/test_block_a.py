"""Tests for block_a generator."""

# Import using absolute path from scripts/
import sys
from pathlib import Path

# Add scripts/ to path for imports
scripts_path = Path(__file__).parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.generators.block_a import (  # noqa: E402
    BLOCK_A_TEMPLATES,
    DEFAULT_REST,
    DEFAULT_ROUNDS,
    generate_block_a,
    get_defaults,
)
from scripts.cli.models.enums import DayType  # noqa: E402
from scripts.cli.models.session import Block  # noqa: E402


class TestBlockAGenerator:
    """Tests for generate_block_a function."""

    def test_block_a_always_has_4_exercises(self):
        """Block A must always have exactly 4 exercises."""
        for day_type in DayType:
            block = generate_block_a(
                day_type=day_type,
                pair_weight=20,
            )
            assert len(block.exercises) == 4, (
                f"Block A for {day_type.value} should have 4 exercises, got {len(block.exercises)}"
            )

    def test_block_a_respects_day_type(self):
        """Block A must use correct exercises for each DayType."""
        # PRACTICE: Swings, Half Snatches, Strict Press, Cleans
        block = generate_block_a(DayType.PRACTICE, pair_weight=20)
        exercise_names = [e.name for e in block.exercises]
        assert "Swings" in exercise_names
        assert "Half Snatches" in exercise_names
        assert "Strict Press" in exercise_names
        assert "Cleans" in exercise_names

    def test_block_a_uses_correct_weights(self):
        """Block A must use pair_weight for all exercises."""
        pair_weight = 24
        block = generate_block_a(DayType.PRACTICE, pair_weight=pair_weight)

        for exercise in block.exercises:
            assert exercise.load_kg == pair_weight, (
                f"Exercise {exercise.name} should have load_kg={pair_weight}, "
                f"got {exercise.load_kg}"
            )

    def test_block_a_returns_valid_block(self):
        """generate_block_a must return a valid Block."""
        block = generate_block_a(DayType.PRACTICE, pair_weight=20)

        assert isinstance(block, Block)
        assert block.name == "Block A: Circuit"
        assert block.block_type == "main"
        assert block.rounds == 5  # Default for PRACTICE
        assert block.rest_seconds == 120  # Default for PRACTICE

    def test_block_a_custom_rounds_override(self):
        """Custom rounds should override default."""
        block = generate_block_a(
            DayType.PRACTICE,
            pair_weight=20,
            rounds=10,
        )
        assert block.rounds == 10

    def test_block_a_custom_rest_override(self):
        """Custom rest_seconds should override default."""
        block = generate_block_a(
            DayType.PRACTICE,
            pair_weight=20,
            rest_seconds=60,
        )
        assert block.rest_seconds == 60

    def test_block_a_all_valid_day_types_work(self):
        """All valid DayType values should generate blocks without errors."""
        # This test ensures all defined DayType values work correctly
        for day_type in DayType:
            block = generate_block_a(day_type=day_type, pair_weight=20)
            assert block is not None
            assert len(block.exercises) == 4


class TestBlockADefaults:
    """Tests for get_defaults and DEFAULT constants."""

    def test_get_defaults_returns_correct_values(self):
        """get_defaults must return correct (rounds, rest) for each DayType."""
        for day_type in DayType:
            rounds, rest = get_defaults(day_type)
            assert rounds == DEFAULT_ROUNDS[day_type]
            assert rest == DEFAULT_REST[day_type]

    def test_practice_defaults(self):
        """PRACTICE day type should have 5 rounds and 120s rest."""
        rounds, rest = get_defaults(DayType.PRACTICE)
        assert rounds == 5
        assert rest == 120

    def test_strength_defaults(self):
        """STRENGTH day type should have 5 rounds and 120s rest."""
        rounds, rest = get_defaults(DayType.STRENGTH)
        assert rounds == 5
        assert rest == 120

    def test_work_capacity_defaults(self):
        """WORK_CAPACITY day type should have 6 rounds and 90s rest."""
        rounds, rest = get_defaults(DayType.WORK_CAPACITY)
        assert rounds == 6
        assert rest == 90


class TestBlockATemplates:
    """Tests for BLOCK_A_TEMPLATES constants."""

    def test_all_day_types_have_templates(self):
        """All DayType values must have templates defined."""
        for day_type in DayType:
            assert day_type in BLOCK_A_TEMPLATES, (
                f"DayType.{day_type.name} missing from BLOCK_A_TEMPLATES"
            )

    def test_all_templates_have_4_exercises(self):
        """All templates must have exactly 4 exercises."""
        for day_type, exercises in BLOCK_A_TEMPLATES.items():
            assert len(exercises) == 4, (
                f"Template for {day_type.value} should have 4 exercises, got {len(exercises)}"
            )

    def test_all_exercises_have_reps(self):
        """All exercises in templates must have positive reps."""
        for day_type, exercises in BLOCK_A_TEMPLATES.items():
            for name, reps in exercises:
                assert reps > 0, f"Exercise '{name}' in {day_type.value} must have positive reps"
