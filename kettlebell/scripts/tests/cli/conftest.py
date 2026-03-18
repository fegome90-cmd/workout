"""Shared fixtures for CLI tests."""

import pytest
from typer.testing import CliRunner


@pytest.fixture
def runner():
    """Return a CliRunner instance."""
    return CliRunner()


@pytest.fixture
def valid_session_args():
    """Return valid arguments for session creation."""
    return {
        "title": "Test Session",
        "day_type": "practice",
        "emphasis": "legs",
        "pair_weight": 20,
        "single_weight": 24,
        "heavy_weight": 32,
    }
