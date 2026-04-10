"""Tests for block_b generator."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

scripts_path = Path(__file__).parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.generators.block_b import _get_finishers, generate_block_b
from scripts.cli.models.enums import Emphasis
from scripts.cli.models.session import Block


@patch("scripts.cli.generators.block_b.get_random_exercise_by_pattern")
class TestBlockBGenerator:
    """Tests for generate_block_b function."""

    def setup_method(self):
        self.conn = MagicMock()

    def test_block_b_has_3_finishers(self, mock_get):
        """Block B must always have exactly 3 finisher exercises."""
        mock_get.return_value = {"canonical_name": "Mocked Finisher"}
        for emphasis in Emphasis:
            block = generate_block_b(
                conn=self.conn,
                emphasis=emphasis,
                single_weight=24,
                heavy_weight=32,
            )
            assert len(block.exercises) == 3, (
                f"Block B for {emphasis.value} should have 3 exercises, got {len(block.exercises)}"
            )

    def test_block_b_respects_emphasis(self, mock_get):
        """Block B must use correct exercises for each Emphasis."""
        mock_get.return_value = {"canonical_name": "Mocked Finisher"}
        
        # LEGS emphasis
        block = generate_block_b(conn=self.conn, emphasis=Emphasis.LEGS, single_weight=24, heavy_weight=32)
        exercise_names = [e.name for e in block.exercises]
        combined_names = " ".join(exercise_names)
        assert "Legs" in combined_names
        
        # CORE emphasis
        block = generate_block_b(conn=self.conn, emphasis=Emphasis.CORE, single_weight=24, heavy_weight=32)
        exercise_names = [e.name for e in block.exercises]
        assert all("Core" in name for name in exercise_names)

    def test_block_b_returns_valid_block(self, mock_get):
        """generate_block_b must return a valid Block."""
        mock_get.return_value = {"canonical_name": "Mocked Finisher"}
        block = generate_block_b(
            conn=self.conn,
            emphasis=Emphasis.CORE,
            single_weight=24,
            heavy_weight=32,
        )

        assert isinstance(block, Block)
        assert block.name == "Block B: Finishers"
        assert block.block_type == "finisher"
        assert block.rounds == 1
        assert block.rest_seconds == 90

    def test_block_b_has_notes(self, mock_get):
        """Block B exercises should have notes."""
        mock_get.return_value = {"canonical_name": "Mocked Finisher"}
        block = generate_block_b(conn=self.conn, emphasis=Emphasis.LEGS, single_weight=24, heavy_weight=32)

        for exercise in block.exercises:
            assert exercise.notes, f"Exercise {exercise.name} should have notes"


@patch("scripts.cli.generators.block_b.get_random_exercise_by_pattern")
class TestGetFinishers:
    """Tests for _get_finishers internal function."""

    def setup_method(self):
        self.conn = MagicMock()

    def test_get_finishers_returns_list(self, mock_get):
        """_get_finishers must return a list."""
        mock_get.return_value = {"canonical_name": "Mocked Finisher"}
        finishers = _get_finishers(conn=self.conn, emphasis=Emphasis.CORE, single_weight=24, heavy_weight=32)
        assert isinstance(finishers, list)
        assert len(finishers) == 3

    def test_get_finishers_legs_structure(self, mock_get):
        """LEGS finishers must have correct structure."""
        mock_get.return_value = {"canonical_name": "Mocked Finisher"}
        finishers = _get_finishers(conn=self.conn, emphasis=Emphasis.LEGS, single_weight=24, heavy_weight=32)

        for f in finishers:
            assert "name" in f
            assert "notes" in f
            assert "load_kg" in f
