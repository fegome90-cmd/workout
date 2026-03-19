"""
TDD tests for user.json config system.

Tests validate:
1. user.json is valid JSON
2. user.json matches JSON Schema (user.schema.json)
3. Business logic consistency rules
4. Loader module (src.user_config) works correctly

Run: uv run pytest tests/test_user_config.py -v
"""

import json
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).parent.parent
USER_JSON = PROJECT_ROOT / "config" / "user.json"
SCHEMA_JSON = PROJECT_ROOT / "config" / "user.schema.json"


# ===========================================================================
# Fixtures
# ===========================================================================


@pytest.fixture(scope="module")
def user_data():
    """Load user.json once per module."""
    with open(USER_JSON, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def schema_data():
    """Load user.schema.json once per module."""
    with open(SCHEMA_JSON, encoding="utf-8") as f:
        return json.load(f)


# ===========================================================================
# Phase 1: File existence & parseable
# ===========================================================================


class TestFileBasics:
    """user.json exists, is valid JSON, has expected top-level keys."""

    def test_user_json_exists(self):
        assert USER_JSON.exists(), f"user.json not found at {USER_JSON}"

    def test_schema_json_exists(self):
        assert SCHEMA_JSON.exists(), f"user.schema.json not found at {SCHEMA_JSON}"

    def test_user_json_is_valid_json(self):
        with open(USER_JSON, encoding="utf-8") as f:
            data = json.load(f)
        assert isinstance(data, dict)

    def test_required_top_level_keys(self, user_data):
        required = {
            "profile",
            "schedule",
            "health",
            "experience",
            "equipment",
            "training_preferences",
        }
        missing = required - set(user_data.keys())
        assert not missing, f"Missing top-level keys: {missing}"

    def test_optional_top_level_keys(self, user_data):
        optional = {
            "progression",
            "output",
            "cli_defaults",
            "$schema",
            "_version",
            "_updated",
            "_description",
        }
        present = optional & set(user_data.keys())
        assert len(present) >= 3, f"Expected at least 3 optional keys, found: {present}"


# ===========================================================================
# Phase 2: JSON Schema validation
# ===========================================================================


class TestSchemaValidation:
    """user.json conforms to user.schema.json via jsonschema library."""

    def test_schema_is_valid_meta_schema(self, schema_data):
        """Schema itself is a valid JSON Schema draft-07+."""
        from jsonschema import Draft7Validator

        Draft7Validator.check_schema(schema_data)

    def test_user_json_matches_schema(self, user_data, schema_data):
        """Full validation of user.json against user.schema.json."""
        from jsonschema import validate, ValidationError

        try:
            validate(instance=user_data, schema=schema_data)
        except ValidationError as e:
            pytest.fail(
                f"Schema validation failed at {'.'.join(str(p) for p in e.absolute_path)}: {e.message}"
            )


# ===========================================================================
# Phase 3: Business logic — schedule consistency
# ===========================================================================


class TestScheduleConsistency:
    """schedule.shift_rotation structure and cycle rules."""

    def test_shift_rotation_has_entries(self, user_data):
        rotation = user_data["schedule"]["shift_rotation"]
        assert len(rotation) >= 2, "shift_rotation must have at least 2 entries"

    def test_cycle_length_matches_rotation(self, user_data):
        cycle = user_data["schedule"]["cycle_length_days"]
        rotation_len = len(user_data["schedule"]["shift_rotation"])
        assert cycle == rotation_len, (
            f"cycle_length_days ({cycle}) != shift_rotation length ({rotation_len})"
        )

    def test_shift_rotation_entries_have_required_fields(self, user_data):
        required = {"day_label", "train", "rpe_cap", "recovery_priority"}
        for i, entry in enumerate(user_data["schedule"]["shift_rotation"]):
            missing = required - set(entry.keys())
            assert not missing, f"shift_rotation[{i}] missing fields: {missing}"

    def test_rpe_caps_in_valid_range(self, user_data):
        for i, entry in enumerate(user_data["schedule"]["shift_rotation"]):
            rpe = entry["rpe_cap"]
            assert 0 <= rpe <= 10, (
                f"shift_rotation[{i}].rpe_cap={rpe} out of range [0, 10]"
            )

    def test_train_false_has_no_session_type(self, user_data):
        """Non-training days should NOT have session_type."""
        for i, entry in enumerate(user_data["schedule"]["shift_rotation"]):
            if not entry["train"]:
                assert "session_type" not in entry, (
                    f"shift_rotation[{i}] has train=false but session_type is set"
                )

    def test_train_true_has_session_type(self, user_data):
        """Training days SHOULD have session_type."""
        for i, entry in enumerate(user_data["schedule"]["shift_rotation"]):
            if entry["train"]:
                assert "session_type" in entry, (
                    f"shift_rotation[{i}] has train=true but no session_type"
                )

    def test_day_labels_are_unique(self, user_data):
        labels = [e["day_label"] for e in user_data["schedule"]["shift_rotation"]]
        assert len(labels) == len(set(labels)), f"Duplicate day_labels found: {labels}"

    def test_at_least_one_training_day(self, user_data):
        training_days = [
            e for e in user_data["schedule"]["shift_rotation"] if e["train"]
        ]
        assert len(training_days) >= 1, "Must have at least 1 training day"


# ===========================================================================
# Phase 4: Business logic — health & injuries
# ===========================================================================


class TestHealthConsistency:
    """health.injuries structure and safe/avoid pattern rules."""

    def test_injuries_is_list(self, user_data):
        assert isinstance(user_data["health"]["injuries"], list)

    def test_injury_entries_have_required_fields(self, user_data):
        required = {"area", "type", "severity", "safe_patterns", "avoid_patterns"}
        for i, injury in enumerate(user_data["health"]["injuries"]):
            missing = required - set(injury.keys())
            assert not missing, f"health.injuries[{i}] missing fields: {missing}"

    def test_safe_patterns_not_empty(self, user_data):
        for i, injury in enumerate(user_data["health"]["injuries"]):
            assert len(injury["safe_patterns"]) > 0, (
                f"health.injuries[{i}].safe_patterns is empty"
            )

    def test_avoid_patterns_not_empty(self, user_data):
        for i, injury in enumerate(user_data["health"]["injuries"]):
            assert len(injury["avoid_patterns"]) > 0, (
                f"health.injuries[{i}].avoid_patterns is empty"
            )


# ===========================================================================
# Phase 5: Business logic — equipment
# ===========================================================================


class TestEquipmentConsistency:
    """Equipment lists are valid and internally consistent."""

    def test_singles_sorted_ascending(self, user_data):
        singles = user_data["equipment"]["kettlebells"]["singles_kg"]
        assert singles == sorted(singles), f"singles_kg not sorted: {singles}"

    def test_doubles_sorted_ascending(self, user_data):
        doubles = user_data["equipment"]["kettlebells"]["doubles_kg"]
        assert doubles == sorted(doubles), f"doubles_kg not sorted: {doubles}"

    def test_doubles_subset_of_singles(self, user_data):
        """Every double weight must also exist as a single."""
        singles = set(user_data["equipment"]["kettlebells"]["singles_kg"])
        doubles = set(user_data["equipment"]["kettlebells"]["doubles_kg"])
        missing = doubles - singles
        assert not missing, f"Double weights not in singles: {missing}"

    def test_weights_positive(self, user_data):
        kb = user_data["equipment"]["kettlebells"]
        for w in kb["singles_kg"]:
            assert w > 0, f"Non-positive single weight: {w}"
        for w in kb["doubles_kg"]:
            assert w > 0, f"Non-positive double weight: {w}"


# ===========================================================================
# Phase 6: Business logic — cli_defaults vs equipment
# ===========================================================================


class TestCLIDefaultsConsistency:
    """CLI defaults reference weights the user actually owns."""

    def test_default_pair_weight_available(self, user_data):
        pair = user_data["cli_defaults"]["default_pair_weight_kg"]
        doubles = user_data["equipment"]["kettlebells"]["doubles_kg"]
        assert pair in doubles, (
            f"default_pair_weight_kg ({pair}) not in doubles_kg {doubles}"
        )

    def test_default_single_weight_available(self, user_data):
        single = user_data["cli_defaults"]["default_single_weight_kg"]
        singles = user_data["equipment"]["kettlebells"]["singles_kg"]
        assert single in singles, (
            f"default_single_weight_kg ({single}) not in singles_kg {singles}"
        )

    def test_default_heavy_weight_available(self, user_data):
        heavy = user_data["cli_defaults"]["default_heavy_weight_kg"]
        singles = user_data["equipment"]["kettlebells"]["singles_kg"]
        assert heavy in singles, (
            f"default_heavy_weight_kg ({heavy}) not in singles_kg {singles}"
        )

    def test_weight_progression_order(self, user_data):
        pair = user_data["cli_defaults"]["default_pair_weight_kg"]
        single = user_data["cli_defaults"]["default_single_weight_kg"]
        heavy = user_data["cli_defaults"]["default_heavy_weight_kg"]
        assert pair <= single <= heavy, (
            f"Weights not in progression order: pair={pair}, single={single}, heavy={heavy}"
        )


# ===========================================================================
# Phase 7: Business logic — experience
# ===========================================================================


class TestExperienceConsistency:
    """Experience data is coherent."""

    def test_experience_years_positive(self, user_data):
        assert user_data["experience"]["years"] > 0

    def test_comfortable_weights_values_valid(self, user_data):
        weights = user_data["experience"]["comfortable_weights_kg"]
        for key, val in weights.items():
            if isinstance(val, (int, float)):
                assert val > 0, (
                    f"comfortable_weights_kg['{key}'] = {val} is not positive"
                )
            else:
                assert val == "bodyweight", (
                    f"comfortable_weights_kg['{key}'] = '{val}' — expected number or 'bodyweight'"
                )

    def test_comfortable_weights_within_equipment(self, user_data):
        """Numeric comfortable weights should be available in singles."""
        singles = set(user_data["equipment"]["kettlebells"]["singles_kg"])
        doubles = set(user_data["equipment"]["kettlebells"]["doubles_kg"])
        all_weights = singles | doubles
        weights = user_data["experience"]["comfortable_weights_kg"]
        for key, val in weights.items():
            if isinstance(val, (int, float)):
                assert val in all_weights, (
                    f"comfortable_weights_kg['{key}']={val} not in available equipment {sorted(all_weights)}"
                )


# ===========================================================================
# Phase 8: Business logic — training_preferences
# ===========================================================================


class TestTrainingPreferences:
    """Training preference constraints."""

    def test_duration_range_valid(self, user_data):
        tp = user_data["training_preferences"]
        target = tp["session_duration_target_min"]
        max_dur = tp["session_duration_max_min"]
        assert 0 < target < max_dur, (
            f"Invalid duration range: target={target}, max={max_dur}"
        )

    def test_core_planes_present(self, user_data):
        planes = user_data["training_preferences"]["core_planes"]
        required_planes = {"sagittal", "frontal", "transversal"}
        missing = required_planes - set(planes.keys())
        assert not missing, f"Missing core_planes: {missing}"


# ===========================================================================
# Phase 9: Loader module (src.user_config)
# ===========================================================================


class TestUserConfigLoader:
    """src.user_config module loads and exposes user.json data."""

    def test_loader_module_importable(self):
        """Module can be imported."""
        import src.user_config as uc

        assert hasattr(uc, "load_user_config")

    def test_load_returns_dict(self):
        """load_user_config() returns a dict."""
        from src.user_config import load_user_config

        data = load_user_config()
        assert isinstance(data, dict)

    def test_load_returns_expected_keys(self):
        """Loaded data has all required sections."""
        from src.user_config import load_user_config

        data = load_user_config()
        required = {"profile", "schedule", "health", "equipment"}
        missing = required - set(data.keys())
        assert not missing, f"Loader missing keys: {missing}"

    def test_get_schedule_returns_rotation(self):
        """get_schedule() returns the shift rotation."""
        from src.user_config import get_schedule

        schedule = get_schedule()
        assert "shift_rotation" in schedule
        assert len(schedule["shift_rotation"]) >= 2

    def test_get_training_day_for_label(self):
        """get_day_config(label) returns correct day entry."""
        from src.user_config import get_day_config

        day = get_day_config("libre_2")
        assert day["train"] is True
        assert isinstance(day["rpe_cap"], int)
        assert 0 <= day["rpe_cap"] <= 10

    def test_get_day_config_invalid_label_raises(self):
        """get_day_config() raises ValueError for unknown labels."""
        from src.user_config import get_day_config

        with pytest.raises(ValueError, match="Unknown day label"):
            get_day_config("INVALID_DAY")

    def test_get_equipment(self):
        """get_equipment() returns KB weights and bodyweight gear."""
        from src.user_config import get_equipment

        eq = get_equipment()
        assert "kettlebells" in eq
        assert "bodyweight" in eq
        assert 16 in eq["kettlebells"]["singles_kg"]

    def test_get_health(self):
        """get_health() returns injury data."""
        from src.user_config import get_health

        health = get_health()
        assert len(health["injuries"]) >= 1
        assert isinstance(health["injuries"][0]["area"], str)
        assert len(health["injuries"][0]["area"]) > 0

    def test_get_cli_defaults(self):
        """get_cli_defaults() returns weight defaults."""
        from src.user_config import get_cli_defaults

        defaults = get_cli_defaults()
        assert isinstance(defaults["default_pair_weight_kg"], (int, float))
        assert defaults["default_pair_weight_kg"] > 0
        assert isinstance(defaults["default_rounds"], int)
        assert defaults["default_rounds"] >= 1

    def test_loader_is_cached(self):
        """Second call doesn't re-read file (singleton pattern)."""
        from src.user_config import load_user_config, reset_cache

        reset_cache()
        data1 = load_user_config()
        data2 = load_user_config()
        assert data1 is data2, "load_user_config() should return cached object"
        reset_cache()  # cleanup for other tests


# ===========================================================================
# Phase 10: Derived helpers
# ===========================================================================


class TestDerivedHelpers:
    """Tests for helper functions in src.user_config."""

    def test_get_profile_returns_dict(self):
        from src.user_config import get_profile

        profile = get_profile()
        assert isinstance(profile, dict)
        assert "name" in profile
        assert isinstance(profile["name"], str)

    def test_get_training_preferences_returns_dict(self):
        from src.user_config import get_training_preferences

        tp = get_training_preferences()
        assert isinstance(tp, dict)
        assert "preferred_structure" in tp
        assert "core_planes" in tp

    def test_get_experience_returns_dict(self):
        from src.user_config import get_experience

        exp = get_experience()
        assert isinstance(exp, dict)
        assert "level" in exp
        assert "years" in exp
        assert isinstance(exp["years"], int)

    def test_get_progression_returns_dict(self):
        from src.user_config import get_progression

        prog = get_progression()
        assert isinstance(prog, dict)
        assert "strategy" in prog

    def test_is_training_day_true(self):
        from src.user_config import is_training_day

        # libre_2 is a training day
        assert is_training_day("libre_2") is True

    def test_is_training_day_false(self):
        from src.user_config import is_training_day

        # libre_1 is NOT a training day
        assert is_training_day("libre_1") is False

    def test_is_training_day_invalid_raises(self):
        from src.user_config import is_training_day

        with pytest.raises(ValueError, match="Unknown day label"):
            is_training_day("NONEXISTENT")

    def test_get_rpe_cap_returns_int(self):
        from src.user_config import get_rpe_cap

        rpe = get_rpe_cap("libre_2")
        assert isinstance(rpe, int)
        assert 0 <= rpe <= 10

    def test_get_rpe_cap_zero_for_rest_day(self):
        from src.user_config import get_rpe_cap

        rpe = get_rpe_cap("libre_1")
        assert rpe == 0

    def test_get_available_weights_singles(self):
        from src.user_config import get_available_weights

        weights = get_available_weights("singles")
        assert isinstance(weights, list)
        assert len(weights) > 0
        assert all(isinstance(w, (int, float)) for w in weights)
        assert weights == sorted(weights)

    def test_get_available_weights_doubles(self):
        from src.user_config import get_available_weights

        weights = get_available_weights("doubles")
        assert isinstance(weights, list)
        assert len(weights) > 0

    def test_get_available_weights_invalid_raises(self):
        from src.user_config import get_available_weights

        with pytest.raises(ValueError, match="Unknown exercise_type"):
            get_available_weights("invalid_type")

    def test_get_safe_patterns_returns_list(self):
        from src.user_config import get_safe_patterns

        patterns = get_safe_patterns()
        assert isinstance(patterns, list)
        assert len(patterns) > 0
        assert all(isinstance(p, str) for p in patterns)

    def test_get_safe_patterns_by_area(self):
        from src.user_config import get_safe_patterns

        patterns = get_safe_patterns(area="lumbar_baja")
        assert isinstance(patterns, list)
        assert len(patterns) > 0

    def test_get_safe_patterns_nonexistent_area(self):
        from src.user_config import get_safe_patterns

        patterns = get_safe_patterns(area="nonexistent_area")
        assert patterns == []

    def test_get_avoid_patterns_returns_list(self):
        from src.user_config import get_avoid_patterns

        patterns = get_avoid_patterns()
        assert isinstance(patterns, list)
        assert len(patterns) > 0

    def test_get_avoid_patterns_by_area(self):
        from src.user_config import get_avoid_patterns

        patterns = get_avoid_patterns(area="lumbar_baja")
        assert isinstance(patterns, list)
        assert len(patterns) > 0

    def test_reset_cache_clears_state(self):
        from src.user_config import load_user_config, reset_cache
        import src.user_config as uc

        # Load config to populate cache
        load_user_config()
        assert uc._cache is not None

        # Reset
        reset_cache()
        assert uc._cache is None

        # Re-load for other tests
        load_user_config()
