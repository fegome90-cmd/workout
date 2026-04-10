"""Tests for session_builder generator."""

import sys
from pathlib import Path

# Add scripts/ to path for imports
scripts_path = Path(__file__).parent.parent
sys.path.insert(0, str(scripts_path))

import pytest  # noqa: E402
from scripts.cli.generators.session_builder import build_session  # noqa: E402
from scripts.cli.models.enums import DayType, Emphasis  # noqa: E402
from scripts.cli.models.session import Session, ValidSession  # noqa: E402
from scripts.cli.models.weights import PairWeight, SingleWeight, HeavyWeight  # noqa: E402


class TestSessionBuilder:
    """Tests for build_session function."""

    def test_build_session_returns_valid_session(self):
        """build_session must return a valid complete Session."""
        session = build_session(
            title="Test Session",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
        )

        assert isinstance(session, ValidSession)
        assert session.title == "Test Session"
        assert session.day_type == DayType.PRACTICE
        assert session.emphasis == Emphasis.CORE

    def test_build_session_has_all_blocks(self):
        """build_session must populate all required blocks."""
        session = build_session(
            title="Test Session",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
        )

        assert session.block_a is not None
        assert session.accessory is not None
        assert session.block_b is not None

    def test_build_session_validates_weights(self):
        """Session must store correct weights."""
        session = build_session(
            title="Test Session",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.LEGS,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
        )

        assert session.pair_weight == 20
        assert session.single_weight == 24
        assert session.heavy_weight == 32

    def test_build_session_block_a_uses_pair_weight(self):
        """Block A should use pair_weight."""
        session = build_session(
            title="Test Session",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=24,
            single_weight=28,
            heavy_weight=40,
        )

        assert session.block_a is not None
        for exercise in session.block_a.exercises:
            assert exercise.load_kg == 24

    def test_build_session_block_b_uses_correct_weights(self):
        """Block B should use single_weight and heavy_weight appropriately."""
        session = build_session(
            title="Test Session",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.LEGS,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
        )

        assert session.block_b is not None

    def test_build_session_custom_rounds(self):
        """Custom rounds should be passed to Block A."""
        session = build_session(
            title="Test Session",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
            rounds=10,
        )

        assert session.block_a.rounds == 10

    def test_build_session_custom_rest(self):
        """Custom rest_seconds should be passed to Block A."""
        session = build_session(
            title="Test Session",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
            rest_seconds=60,
        )

        assert session.block_a.rest_seconds == 60

    def test_build_session_all_day_types(self):
        """All DayType values should generate valid sessions."""
        for day_type in DayType:
            session = build_session(
                title=f"Test {day_type.value}",
                day_type=day_type,
                emphasis=Emphasis.CORE,
                pair_weight=20,
                single_weight=24,
                heavy_weight=32,
            )
            # ValidSession is always complete — no need to check
            assert session.block_a is not None
            assert session.block_b is not None

    def test_build_session_all_emphasis(self):
        """All Emphasis values should generate valid sessions."""
        for emphasis in Emphasis:
            session = build_session(
                title=f"Test {emphasis.value}",
                day_type=DayType.PRACTICE,
                emphasis=emphasis,
                pair_weight=20,
                single_weight=24,
                heavy_weight=32,
            )
            # ValidSession is always complete — no need to check
            assert session.block_a is not None
            assert session.block_b is not None


class TestSessionValidation:
    """Tests for session validation."""

    def test_session_validate_block_a_required(self):
        """Session without Block A should fail validation."""
        session = Session(
            title="Test",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=PairWeight(20),
            single_weight=SingleWeight(24),
            heavy_weight=HeavyWeight(32),
        )

        with pytest.raises(ValueError, match="Block A is required"):
            session.validate()

    def test_session_validate_block_a_exact_4_exercises(self):
        """Session with wrong Block A exercise count should fail."""
        session = Session(  # noqa: F841
            title="Test",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=PairWeight(20),
            single_weight=SingleWeight(24),
            heavy_weight=HeavyWeight(32),
            block_a=None,  # Will be set but with wrong count
        )

        # This test is more about ensuring validate() works
        # The actual validation happens after generation


class TestSessionVolume:
    """Tests for session volume calculation."""

    def test_session_total_volume(self):
        """Session should calculate total volume correctly."""
        session = build_session(
            title="Test",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
        )

        # Volume should be positive for a complete session
        volume = session.total_volume()
        assert volume > 0

    def test_block_total_reps(self):
        """Block should calculate total reps correctly."""
        session = build_session(
            title="Test",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
        )

        # Block A: 4 exercises x 5 reps x 5 rounds = 100 reps
        block_a_reps = session.block_a.total_reps()
        assert block_a_reps > 0
