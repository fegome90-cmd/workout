"""Pytest configuration and fixtures for CLI tests."""

import sys
from pathlib import Path

import pytest

# Add scripts to path for imports
scripts_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.models.enums import DayType, Emphasis  # noqa: E402
from scripts.cli.models.session import Session  # noqa: E402
from scripts.cli.models.weights import HeavyWeight, PairWeight, SingleWeight  # noqa: E402


# Factory for creating test sessions
@pytest.fixture
def session_factory():
    """Factory fixture for creating test sessions."""

    def _create_session(
        title: str = "Test Session",
        day_type: DayType = DayType.PRACTICE,
        emphasis: Emphasis = Emphasis.CORE,
        pair_weight: int = 20,
        single_weight: int = 24,
        heavy_weight: int = 32,
    ) -> Session:
        """Create a basic session for testing."""
        return Session(
            title=title,
            day_type=day_type,
            emphasis=emphasis,
            pair_weight=PairWeight(pair_weight),
            single_weight=SingleWeight(single_weight),
            heavy_weight=HeavyWeight(heavy_weight),
        )

    return _create_session


@pytest.fixture
def sample_practice_session() -> Session:
    """Create a sample PRACTICE session."""
    return Session(
        title="Test Practice Session",
        day_type=DayType.PRACTICE,
        emphasis=Emphasis.CORE,
        pair_weight=PairWeight(20),
        single_weight=SingleWeight(24),
        heavy_weight=HeavyWeight(32),
    )


@pytest.fixture
def sample_strength_session() -> Session:
    """Create a sample STRENGTH session."""
    return Session(
        title="Test Strength Session",
        day_type=DayType.STRENGTH,
        emphasis=Emphasis.LEGS,
        pair_weight=PairWeight(24),
        single_weight=SingleWeight(28),
        heavy_weight=HeavyWeight(40),
    )


@pytest.fixture
def all_day_types():
    """Return all DayType enum values."""
    return list(DayType)


@pytest.fixture
def all_emphasis_types():
    """Return all Emphasis enum values."""
    return list(Emphasis)
