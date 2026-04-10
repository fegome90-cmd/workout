"""Tests for block_a generator."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

scripts_path = Path(__file__).parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.generators.block_a import (
    DEFAULT_REST,
    DEFAULT_ROUNDS,
    generate_block_a,
    get_defaults,
)
from scripts.cli.models.enums import DayType
from scripts.cli.models.session import Block


@patch("scripts.cli.generators.block_a.get_random_exercise_by_pattern")
class TestBlockAGenerator:
    """Tests for generate_block_a function."""

    def setup_method(self):
        self.conn = MagicMock()

    def test_block_a_always_has_4_exercises(self, mock_get):
        """Block A must always have exactly 4 exercises."""
        mock_get.return_value = {"canonical_name": "Mocked Ex"}
        for day_type in DayType:
            block = generate_block_a(
                conn=self.conn,
                day_type=day_type,
                pair_weight=20,
            )
            assert len(block.exercises) == 4, (
                f"Block A for {day_type.value} should have 4 exercises, got {len(block.exercises)}"
            )

    def test_block_a_respects_day_type(self, mock_get):
        """Block A must use correct exercises for each DayType."""
        mock_get.side_effect = [
            {"canonical_name": "Kettlebell Swing"},
            {"canonical_name": "Kettlebell Clean"},
            {"canonical_name": "Kettlebell Strict Press"},
            {"canonical_name": "Kettlebell Front Squat"},
        ]
        block = generate_block_a(conn=self.conn, day_type=DayType.PRACTICE, pair_weight=20)
        exercise_names = [e.name for e in block.exercises]
        assert "Kettlebell Swing" in exercise_names
        assert "Kettlebell Clean" in exercise_names
        assert "Kettlebell Strict Press" in exercise_names
        assert "Kettlebell Front Squat" in exercise_names

    def test_block_a_uses_correct_weights(self, mock_get):
        """Block A must use pair_weight for all exercises."""
        mock_get.return_value = {"canonical_name": "Mocked Ex"}
        pair_weight = 24
        block = generate_block_a(conn=self.conn, day_type=DayType.PRACTICE, pair_weight=pair_weight)

        for exercise in block.exercises:
            assert exercise.load_kg == pair_weight

    def test_block_a_returns_valid_block(self, mock_get):
        """generate_block_a must return a valid Block."""
        mock_get.return_value = {"canonical_name": "Mocked Ex"}
        block = generate_block_a(conn=self.conn, day_type=DayType.PRACTICE, pair_weight=20)

        assert isinstance(block, Block)
        assert block.name == "Block A: Circuit"
        assert block.block_type == "main"
        assert block.rounds == 5  # Default for PRACTICE
        assert block.rest_seconds == 120  # Default for PRACTICE

    def test_block_a_custom_rounds_override(self, mock_get):
        """Custom rounds should override default."""
        mock_get.return_value = {"canonical_name": "Mocked Ex"}
        block = generate_block_a(
            conn=self.conn,
            day_type=DayType.PRACTICE,
            pair_weight=20,
            rounds=10,
        )
        assert block.rounds == 10

    def test_block_a_custom_rest_override(self, mock_get):
        """Custom rest_seconds should override default."""
        mock_get.return_value = {"canonical_name": "Mocked Ex"}
        block = generate_block_a(
            conn=self.conn,
            day_type=DayType.PRACTICE,
            pair_weight=20,
            rest_seconds=60,
        )
        assert block.rest_seconds == 60


class TestBlockADefaults:
    """Tests for get_defaults and DEFAULT constants."""

    def test_get_defaults_returns_correct_values(self):
        """get_defaults must return correct (rounds, rest) for each DayType."""
        for day_type in DayType:
            rounds, rest = get_defaults(day_type)
            assert rounds == DEFAULT_ROUNDS[day_type]
            assert rest == DEFAULT_REST[day_type]
