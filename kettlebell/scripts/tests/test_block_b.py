"""Tests for block_b generator."""

import sys
from pathlib import Path

# Add scripts/ to path for imports
scripts_path = Path(__file__).parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.generators.block_b import _get_finishers, generate_block_b  # noqa: E402
from scripts.cli.models.enums import Emphasis  # noqa: E402
from scripts.cli.models.session import Block  # noqa: E402


class TestBlockBGenerator:
    """Tests for generate_block_b function."""

    def test_block_b_has_3_finishers(self):
        """Block B must always have exactly 3 finisher exercises."""
        for emphasis in Emphasis:
            block = generate_block_b(
                emphasis=emphasis,
                single_weight=24,
                heavy_weight=32,
            )
            assert len(block.exercises) == 3, (
                f"Block B for {emphasis.value} should have 3 exercises, got {len(block.exercises)}"
            )

    def test_block_b_respects_emphasis(self):
        """Block B must use correct exercises for each Emphasis."""
        # LEGS emphasis should include lunges and goblet squats
        block = generate_block_b(Emphasis.LEGS, single_weight=24, heavy_weight=32)
        exercise_names = [e.name for e in block.exercises]
        combined_names = " ".join(exercise_names)
        assert "Legs" in combined_names
        assert "Goblet Squats" in combined_names  # Full name is "C: Legs - Goblet Squats"

        # PULLUPS emphasis should include pull-up work
        block = generate_block_b(Emphasis.PULLUPS, single_weight=24, heavy_weight=32)
        exercise_names = [e.name for e in block.exercises]
        combined_names = " ".join(exercise_names)
        assert "Pull" in combined_names

        # DIPS emphasis should include press work
        block = generate_block_b(Emphasis.DIPS, single_weight=24, heavy_weight=32)
        exercise_names = [e.name for e in block.exercises]
        combined_names = " ".join(exercise_names)
        assert "Press" in combined_names

        # CORE emphasis should include core exercises
        block = generate_block_b(Emphasis.CORE, single_weight=24, heavy_weight=32)
        exercise_names = [e.name for e in block.exercises]
        combined_names = " ".join(exercise_names)
        assert "Core" in " ".join(exercise_names)

    def test_block_b_returns_valid_block(self):
        """generate_block_b must return a valid Block."""
        block = generate_block_b(
            emphasis=Emphasis.CORE,
            single_weight=24,
            heavy_weight=32,
        )

        assert isinstance(block, Block)
        assert block.name == "Block B: Finishers"
        assert block.block_type == "finisher"
        assert block.rounds == 1
        assert block.rest_seconds == 90

    def test_block_b_uses_correct_weights_for_single(self):
        """Single weight exercises should use single_weight."""
        block = generate_block_b(Emphasis.LEGS, single_weight=24, heavy_weight=32)

        # Find exercises that should use single_weight
        lunges_exercise = next((e for e in block.exercises if "Lunges" in e.name), None)
        if lunges_exercise:
            assert lunges_exercise.load_kg == 24

    def test_block_b_uses_correct_weights_for_heavy(self):
        """Heavy weight exercises should use heavy_weight."""
        block = generate_block_b(Emphasis.LEGS, single_weight=24, heavy_weight=32)

        # Goblet Squats should use heavy weight
        goblet_exercise = next((e for e in block.exercises if "Goblet Squats" in e.name), None)
        if goblet_exercise:
            assert goblet_exercise.load_kg == 32

    def test_block_b_has_notes(self):
        """Block B exercises should have notes."""
        block = generate_block_b(Emphasis.LEGS, single_weight=24, heavy_weight=32)

        for exercise in block.exercises:
            assert exercise.notes, f"Exercise {exercise.name} should have notes"

    def test_block_b_all_emphasis_types(self):
        """All Emphasis types should generate valid blocks."""
        for emphasis in Emphasis:
            block = generate_block_b(
                emphasis=emphasis,
                single_weight=20,
                heavy_weight=32,
            )
            assert block is not None
            assert len(block.exercises) == 3


class TestGetFinishers:
    """Tests for _get_finishers internal function."""

    def test_get_finishers_returns_list(self):
        """_get_finishers must return a list."""
        finishers = _get_finishers(Emphasis.CORE, single_weight=24, heavy_weight=32)
        assert isinstance(finishers, list)
        assert len(finishers) == 3

    def test_get_finishers_legs_structure(self):
        """LEGS finishers must have correct structure."""
        finishers = _get_finishers(Emphasis.LEGS, single_weight=24, heavy_weight=32)

        for f in finishers:
            assert "name" in f
            assert "notes" in f
            assert "load_kg" in f

    def test_get_finishers_pullups_structure(self):
        """PULLUPS finishers must have correct structure."""
        finishers = _get_finishers(Emphasis.PULLUPS, single_weight=24, heavy_weight=32)

        for f in finishers:
            assert "name" in f
            assert "notes" in f

    def test_get_finishers_dips_structure(self):
        """DIPS finishers must have correct structure."""
        finishers = _get_finishers(Emphasis.DIPS, single_weight=24, heavy_weight=32)

        for f in finishers:
            assert "name" in f
            assert "notes" in f

    def test_get_finishers_core_structure(self):
        """CORE finishers must have correct structure."""
        finishers = _get_finishers(Emphasis.CORE, single_weight=24, heavy_weight=32)

        for f in finishers:
            assert "name" in f
            assert "notes" in f


class TestBlockBDefaults:
    """Tests for default values in Block B."""

    def test_block_b_finisher_rounds(self):
        """Block B finisher should have 1 round."""
        block = generate_block_b(Emphasis.CORE, single_weight=24, heavy_weight=32)
        assert block.rounds == 1

    def test_block_b_finisher_rest(self):
        """Block B finisher should have 90s rest."""
        block = generate_block_b(Emphasis.CORE, single_weight=24, heavy_weight=32)
        assert block.rest_seconds == 90
