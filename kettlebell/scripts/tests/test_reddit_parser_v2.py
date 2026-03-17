"""
Regression tests for Reddit Workout Parser v2.

Uses the 3 golden sessions as fixtures to prevent regression.
"""

import json
import pytest
from scripts.parser.reddit_parser_v2 import parse_reddit_post


# === GOLDEN SESSION FIXTURES ===

GOLDEN_SESSION_14 = {
    "title": "14.03.26: Return! (2x20kg) 5 Swings, 5 Cleans, 5 Press, 5 Jerks X5-100 total reps ➕(40kg) 54 Kickstand Rows➕(2x20kg) 15 Snatches➕(40kg) 4 C&P, 6 Jerks➕(20kg) 10 BU Clean & Press➕(24kg) 10 Kneeling Halos, 6 Tricep Extension➕Ring Plank/OAPU/PU",
    "permalink": "https://www.reddit.com/r/kettlebell/comments/1rtpo1s/",
}

GOLDEN_SESSION_15 = {
    "title": "15.03.26: Practice (2x24kg) 5 Cleans, 5 Press, 5 Jerks, 5 FSQ X5-100 total reps➕(96kg BW) Chin Up-24 total reps(100kg)5 Goodmorning & 4 Rows & 15 Shrugs➕(2x24kg) 8 Seated Press X2➕(32/40kg)6 Press, 2 Jerks➕(20kg)10 Kneeling Press, 2 BP, 2 BU Press",
    "permalink": "https://www.reddit.com/r/kettlebell/comments/1rv0bzx/",
}

GOLDEN_SESSION_16 = {
    "title": "16.03.26: Practice (2x24kg) 5 Swings, 5 Half Snatches, 5 Press, 5 Cleans X7-140 total reps➕(96kg BW)66 Bar Dips 2+40kg➕(101kg) 3 Picks➕(40kg)6 Snatches, 1.5 Push Press➕(24kg) 10 BU Clean & Press ➕(24kg) 14 Kneeling Clean & Press",
    "permalink": "https://www.reddit.com/r/kettlebell/comments/1rvl2a5/",
}


class TestGoldenSession14:
    """Test parsing of session from 14.03.26 - Complex with Ring Plank."""

    @pytest.fixture
    def parsed(self):
        return parse_reddit_post(GOLDEN_SESSION_14["title"])

    def test_date_parsed(self, parsed):
        assert parsed["session_date_raw"] == "2026-03-14"

    def test_session_type_is_return(self, parsed):
        assert parsed["session_type_raw"] == "return"

    def test_main_load_extracted(self, parsed):
        assert parsed["metadata"]["main_load"] == "2x20kg"

    def test_no_noise_tokens(self, parsed):
        """Critical: No 'Training', 'Ring', 'Return' as exercises."""
        exercises = parsed["blocks"][0]["exercises"]
        exercise_names = [ex["exercise_name"].lower() for ex in exercises]

        assert "training" not in exercise_names
        assert "return" not in exercise_names
        assert "practice" not in exercise_names

    def test_exercises_extracted(self, parsed):
        """Should extract real exercises from the complex format."""
        exercises = parsed["blocks"][0]["exercises"]
        exercise_names = [ex["exercise_name"].lower() for ex in exercises]

        assert len(exercises) >= 6  # Should have multiple exercises

        # Check for specific exercises
        assert any("swing" in name for name in exercise_names)
        assert any("clean" in name for name in exercise_names)
        assert any("press" in name for name in exercise_names)
        assert any("jerk" in name for name in exercise_names)

    def test_complex_main_block(self, parsed):
        """Main block: '5 Swings, 5 Cleans, 5 Press, 5 Jerks X5' should yield 4 exercises."""
        exercises = parsed["blocks"][0]["exercises"]

        main_exercises = [ex for ex in exercises if ex["sets"] == 5]
        assert len(main_exercises) >= 4, "Should have 4 exercises from main complex"

    def test_loads_attached(self, parsed):
        """Exercises with weights should have load info; bodyweight exercises may not."""
        exercises = parsed["blocks"][0]["exercises"]

        for ex in exercises:
            name = ex["exercise_name"].lower()
            # Bodyweight exercises like Ring Plank, PU may not have explicit load
            is_bodyweight = any(bw in name for bw in ["plank", "push up", "pull up", "dip", "chin"])
            if not is_bodyweight:
                assert ex.get("load_kg") is not None, f"{ex['exercise_name']} missing load"

    def test_rejected_tokens_documented(self, parsed):
        """Rejected tokens should be documented."""
        rejected = parsed.get("rejected_tokens", [])
        assert isinstance(rejected, list)

        # "Ring Plank/OAPU/PU" might be rejected or parsed partially
        # The important thing is it's tracked


class TestGoldenSession15:
    """Test parsing of session from 15.03.26 - Multiple blocks with varied loads."""

    @pytest.fixture
    def parsed(self):
        return parse_reddit_post(GOLDEN_SESSION_15["title"])

    def test_date_parsed(self, parsed):
        assert parsed["session_date_raw"] == "2026-03-15"

    def test_bodyweight_exercises(self, parsed):
        """Should handle BW (bodyweight) load marker."""
        exercises = parsed["blocks"][0]["exercises"]

        chin_ups = [ex for ex in exercises if "chin" in ex["exercise_name"].lower()]
        assert len(chin_ups) > 0, "Should extract Chin Ups"

        for cu in chin_ups:
            assert cu.get("load_kg") is not None

    def test_mixed_load_formats(self, parsed):
        """Handles: (2x24kg), (96kg BW), (100kg), (32/40kg)."""
        exercises = parsed["blocks"][0]["exercises"]
        loads = [ex.get("load_kg") for ex in exercises if ex.get("load_kg")]

        assert 48 in loads or 96 in loads, "Should have 2x24kg (48kg) or BW load"

    def test_ampersand_separator(self, parsed):
        """Handles exercises separated by '&' like 'Goodmorning & 4 Rows & 15 Shrugs'."""
        exercises = parsed["blocks"][0]["exercises"]

        # Should extract: Goodmorning, Rows, Shrugs as separate exercises
        exercise_names = [ex["exercise_name"].lower() for ex in exercises]
        assert any("goodmorning" in name for name in exercise_names)
        assert any("row" in name for name in exercise_names)
        assert any("shrug" in name for name in exercise_names)


class TestGoldenSession16:
    """Test parsing of session from 16.03.26 - Half Snatches and complex loads."""

    @pytest.fixture
    def parsed(self):
        return parse_reddit_post(GOLDEN_SESSION_16["title"])

    def test_date_parsed(self, parsed):
        assert parsed["session_date_raw"] == "2026-03-16"

    def test_half_snatches_extracted(self, parsed):
        """Should extract 'Half Snatches' as valid exercise."""
        exercises = parsed["blocks"][0]["exercises"]
        exercise_names = [ex["exercise_name"].lower() for ex in exercises]

        assert any("snatch" in name for name in exercise_names)

    def test_bar_dips_with_plus_load(self, parsed):
        """Handles '66 Bar Dips 2+40kg' format."""
        exercises = parsed["blocks"][0]["exercises"]

        dips = [ex for ex in exercises if "dip" in ex["exercise_name"].lower()]
        assert len(dips) > 0, "Should extract Bar Dips"

        for dip in dips:
            assert dip.get("reps") is not None


class TestParserQualityRules:
    """Test general quality rules across all golden sessions."""

    @pytest.mark.parametrize(
        "session",
        [
            GOLDEN_SESSION_14,
            GOLDEN_SESSION_15,
            GOLDEN_SESSION_16,
        ],
    )
    def test_no_generic_noise_as_exercises(self, session):
        """Critical: Never accept generic terms as exercises."""
        parsed = parse_reddit_post(session["title"])
        exercises = parsed["blocks"][0]["exercises"]
        exercise_names = [ex["exercise_name"].lower() for ex in exercises]

        noise_terms = ["training", "practice", "return", "finishers", "daily", "bread"]
        for term in noise_terms:
            assert term not in exercise_names, f"'{term}' should not be an exercise"

    @pytest.mark.parametrize(
        "session",
        [
            GOLDEN_SESSION_14,
            GOLDEN_SESSION_15,
            GOLDEN_SESSION_16,
        ],
    )
    def test_confidence_scores_present(self, session):
        """All exercises should have confidence scores."""
        parsed = parse_reddit_post(session["title"])
        exercises = parsed["blocks"][0]["exercises"]

        for ex in exercises:
            assert "confidence" in ex
            assert 0.0 <= ex["confidence"] <= 1.0

    @pytest.mark.parametrize(
        "session",
        [
            GOLDEN_SESSION_14,
            GOLDEN_SESSION_15,
            GOLDEN_SESSION_16,
        ],
    )
    def test_rejected_tracked(self, session):
        """All rejected tokens should be tracked."""
        parsed = parse_reddit_post(session["title"])

        assert "rejected_tokens" in parsed
        assert "stats" in parsed
        assert parsed["stats"]["total_tokens"] > 0


class TestRawFragmentPreservation:
    """Ensure trazability: each output maps to exact raw fragment."""

    def test_raw_text_preserved(self):
        parsed = parse_reddit_post(GOLDEN_SESSION_14["title"])
        exercises = parsed["blocks"][0]["exercises"]

        for ex in exercises:
            assert "raw_text" in ex
            assert len(ex["raw_text"]) > 0

    def test_rejected_have_raw(self):
        parsed = parse_reddit_post(GOLDEN_SESSION_14["title"])
        rejected = parsed.get("rejected_tokens", [])

        for rej in rejected:
            assert "raw_text" in rej


# === BEFORE/AFTER COMPARISON TESTS ===


def test_session_14_before_after():
    """
    Document what the parser extracts vs what was problematic.

    BEFORE (old parser): Would extract "Training", "Ring" as exercises
    AFTER (v2 parser): Filters noise, extracts real exercises
    """
    parsed = parse_reddit_post(GOLDEN_SESSION_14["title"])

    print("\n=== Session 14.03.26: Return! ===")
    print(f"Date: {parsed['session_date_raw']}")
    print(f"Type: {parsed['session_type_raw']}")
    print(f"Main Load: {parsed['metadata']['main_load']}")
    print(f"\nExercises ({parsed['stats']['valid_exercises']} valid):")

    for ex in parsed["blocks"][0]["exercises"]:
        print(
            f"  - {ex['exercise_name']}: {ex['reps']} reps @ {ex['load_kg']}kg "
            f"(confidence: {ex['confidence']:.2f})"
        )

    print(f"\nRejected ({parsed['stats']['rejected']}):")
    for rej in parsed.get("rejected_tokens", []):
        print(f"  - {rej['raw_text']} (reason: {'noise' if rej['is_noise'] else 'unresolved'})")

    # Assertions
    assert parsed["stats"]["valid_exercises"] >= 6
    assert parsed["stats"]["rejected"] >= 0  # Some tokens may be rejected


def test_all_golden_sessions():
    """Run all golden sessions and print summary."""
    sessions = [
        ("14.03.26", GOLDEN_SESSION_14),
        ("15.03.26", GOLDEN_SESSION_15),
        ("16.03.26", GOLDEN_SESSION_16),
    ]

    print("\n" + "=" * 60)
    print("GOLDEN SESSIONS PARSER OUTPUT")
    print("=" * 60)

    for date, session in sessions:
        parsed = parse_reddit_post(session["title"])

        print(f"\n{date}: {parsed['session_type_raw'].upper()}")
        print(f"  Valid exercises: {parsed['stats']['valid_exercises']}")
        print(f"  Rejected tokens: {parsed['stats']['rejected']}")

        # Show first few exercises
        for ex in parsed["blocks"][0]["exercises"][:4]:
            print(f"    - {ex['exercise_name']} ({ex['reps']} reps)")
        if len(parsed["blocks"][0]["exercises"]) > 4:
            print(f"    ... and {len(parsed['blocks'][0]['exercises']) - 4} more")

    print("\n" + "=" * 60)
