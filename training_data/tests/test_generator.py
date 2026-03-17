"""
Tests for generator.py - workout generator CLI.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Import from generator module
from generator import (  # type: ignore[import-not-found]
    _parse_json_field,
    CATEGORY_BALLISTIC,
    CATEGORY_GRIND,
    CATEGORY_ACCESSORY,
    CATEGORY_CONDITIONING,
    BLOCK_A_LIMIT,
    ACCESSORY_LIMIT,
    FINISHER_LIMIT,
    EXERCISE_QUERY_LIMIT,
    VALID_MUSCLE_GROUPS,
)


# Tests for _parse_json_field
class TestParseJsonField:
    """Tests for JSON parsing helper."""

    def test_valid_json_returns_list(self):
        """Valid JSON string should return parsed list."""
        result = _parse_json_field('["shoulders", "chest"]')
        assert result == ["shoulders", "chest"]

    def test_invalid_json_returns_default(self):
        """Invalid JSON should return default empty list."""
        result = _parse_json_field("invalid_json")
        assert result == []

    def test_none_returns_default(self):
        """None input should return default empty list."""
        result = _parse_json_field(None)
        assert result == []

    def test_empty_string_returns_default(self):
        """Empty string should return default empty list."""
        result = _parse_json_field("")
        assert result == []

    def test_custom_default(self):
        """Custom default value should be returned on error."""
        result = _parse_json_field("invalid", default=["default"])
        assert result == ["default"]

    def test_valid_json_object(self):
        """Valid JSON object should return dict."""
        result = _parse_json_field('{"key": "value"}')
        assert result == {"key": "value"}


# Tests for constants
class TestConstants:
    """Tests for module constants."""

    def test_category_constants_exist(self):
        """Category constants should be defined."""
        assert CATEGORY_BALLISTIC == "ballistic"
        assert CATEGORY_GRIND == "grind"
        assert CATEGORY_ACCESSORY == "accessory"
        assert CATEGORY_CONDITIONING == "conditioning"

    def test_limit_constants_exist(self):
        """Limit constants should be defined."""
        assert BLOCK_A_LIMIT == 4
        assert ACCESSORY_LIMIT == 1
        assert FINISHER_LIMIT == 3
        assert EXERCISE_QUERY_LIMIT == 10

    def test_valid_muscle_groups_defined(self):
        """VALID_MUSCLE_GROUPS should be a non-empty set."""
        assert isinstance(VALID_MUSCLE_GROUPS, (set, frozenset))
        assert len(VALID_MUSCLE_GROUPS) > 0
        assert "shoulders" in VALID_MUSCLE_GROUPS
        assert "chest" in VALID_MUSCLE_GROUPS

    def test_all_expected_muscles_present(self):
        """All expected muscle groups should be present."""
        expected = {"shoulders", "chest", "back", "biceps", "triceps", "quads"}
        for muscle in expected:
            assert muscle in VALID_MUSCLE_GROUPS, f"Missing: {muscle}"
