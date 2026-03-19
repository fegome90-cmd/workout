"""
Regression tests for Reddit Workout Parser v2.

Uses the 3 golden sessions as fixtures to prevent regression.
"""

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

        assert len(exercises) >= 4

        assert any("swing" in name for name in exercise_names)
        assert any("clean" in name for name in exercise_names)
        assert any("press" in name for name in exercise_names)
        assert any("jerk" in name for name in exercise_names)

    def test_complex_main_block(self, parsed):
        """Main block: '5 Swings, 5 Cleans, 5 Press, 5 Jerks X5' should yield 4 exercises."""
        exercises = parsed["blocks"][0]["exercises"]

        main_exercises = [ex for ex in exercises if ex["sets"] == 5]
        assert len(main_exercises) >= 4, "Should have 4 exercises from main complex"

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
        """Should handle BW (bodyweight) load marker — chin up is in Block 2."""
        all_exercises = []
        for block in parsed["blocks"]:
            all_exercises.extend(block["exercises"])

        chin_ups = [ex for ex in all_exercises if "chin" in ex["exercise_name"].lower()]
        assert len(chin_ups) > 0, "Should extract Chin Ups"

    def test_mixed_load_formats(self, parsed):
        """Handles: (2x24kg), (96kg BW), (100kg), (32/40kg)."""
        all_exercises = []
        for block in parsed["blocks"]:
            all_exercises.extend(block["exercises"])
        loads = [ex.get("load_kg") for ex in all_exercises if ex.get("load_kg")]

        assert 32 in loads or 20 in loads, f"Should have accessory loads (32kg, 20kg), got: {loads}"

    def test_ampersand_separator(self, parsed):
        """Handles exercises separated by '&' like 'Goodmorning & 4 Rows & 15 Shrugs'."""
        all_exercises = []
        for block in parsed["blocks"]:
            all_exercises.extend(block["exercises"])

        exercise_names = [ex["exercise_name"].lower() for ex in all_exercises]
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
        """Handles '66 Bar Dips 2+40kg' format — bar dips is in Block 2."""
        all_exercises = []
        for block in parsed["blocks"]:
            all_exercises.extend(block["exercises"])

        dips = [ex for ex in all_exercises if "dip" in ex["exercise_name"].lower()]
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
        for block in parsed["blocks"]:
            for ex in block["exercises"]:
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
        assert parsed["stats"]["total_exercises"] >= 0


# === ACCEPTANCE CRITERIA TESTS (Batch 2) ===


class TestAcceptanceCriteriaBatch2:
    """
    Tests for the 5 acceptance criteria from the batch 2 fix.

    Bug cases:
    1. BU Clean & Press, Kneeling Clean & Press → no orphan Press
    2. Bar Dips 2+40kg → clean name, no 240kg
    3. Chin Up(100kg)5 Goodmorning → split correctly
    4. (32/40kg)6 Press → no 40kg) residue
    5. 1.5 Push Press → fractional reps preserved
    """

    def test_no_orphan_press_from_bu_clean_and_press(self):
        """Bug fix: BU Clean & Press should NOT produce orphan 'Press' in that block."""
        parsed = parse_reddit_post(GOLDEN_SESSION_14["title"])
        bu_block = parsed["blocks"][4]
        names = [ex["exercise_name"].lower() for ex in bu_block["exercises"]]

        assert "press" not in names, f"BU Clean & Press block should not have orphan press: {names}"
        assert any("bottoms up clean & press" in n for n in names)

    def test_no_orphan_press_from_kneeling_clean_and_press(self):
        """Bug fix: Kneeling Clean & Press should NOT produce orphan 'Press' in that block."""
        parsed = parse_reddit_post(GOLDEN_SESSION_16["title"])
        kneeling_block = parsed["blocks"][5]
        names = [ex["exercise_name"].lower() for ex in kneeling_block["exercises"]]

        assert "press" not in names, (
            f"Kneeling Clean & Press block should not have orphan press: {names}"
        )
        assert any("kneeling clean & press" in n for n in names)

    def test_no_orphan_press_from_fractional_push_press(self):
        """Bug fix: '1.5 Push Press' should NOT produce orphan 'Press' in that block."""
        parsed = parse_reddit_post(GOLDEN_SESSION_16["title"])
        push_block = parsed["blocks"][3]
        names = [ex["exercise_name"].lower() for ex in push_block["exercises"]]

        assert "press" not in names, f"1.5 Push Press block should not have orphan press: {names}"
        assert any("push press" in n for n in names)

    def test_bar_dips_2plus40kg_clean_name_no_240kg(self):
        """Bug fix: 'Bar Dips 2+40kg' → clean name 'bar dips', NOT 'bar dips 2+40kg'."""
        parsed = parse_reddit_post(GOLDEN_SESSION_16["title"])

        dips = []
        for block in parsed["blocks"]:
            for ex in block["exercises"]:
                if "dip" in ex["exercise_name"].lower():
                    dips.append(ex)

        assert len(dips) > 0, "Should extract Bar Dips"

        for dip in dips:
            name = dip["exercise_name"].lower()
            assert "2+40kg" not in name, f"Name should not contain '2+40kg': {name}"
            assert "240kg" not in name, f"Name should not contain '240kg': {name}"
            assert name.strip() == "bar dips", f"Name should be 'bar dips', got: {name}"

    def test_bar_dips_2plus40kg_no_false_load(self):
        """Bug fix: Bar Dips 2+40kg should NOT produce load_kg=240."""
        parsed = parse_reddit_post(GOLDEN_SESSION_16["title"])

        for block in parsed["blocks"]:
            for ex in block["exercises"]:
                if "dip" in ex["exercise_name"].lower():
                    assert ex["load_kg"] != 240.0, f"Should not produce 240kg load: {ex}"

    def test_chin_up_100kg_5_goodmorning_split(self):
        """Bug fix: (100kg)5 Goodmorning should split into goodmorning + chin up."""
        parsed = parse_reddit_post(GOLDEN_SESSION_15["title"])

        all_names = []
        for block in parsed["blocks"]:
            for ex in block["exercises"]:
                all_names.append(ex["exercise_name"].lower())

        assert "goodmorning" in all_names, f"Should extract goodmorning: {all_names}"
        assert "chin up" in all_names, f"Should extract chin up: {all_names}"

        fused = [n for n in all_names if "goodmorning" in n and "chin" in n]
        assert len(fused) == 0, f"Should NOT fuse chin up + goodmorning: {fused}"

    def test_chin_up_100kg_5_goodmorning_goodmorning_reps(self):
        """Bug fix: goodmorning from malformed prefix should have 5 reps."""
        parsed = parse_reddit_post(GOLDEN_SESSION_15["title"])

        for block in parsed["blocks"]:
            for ex in block["exercises"]:
                if ex["exercise_name"].lower() == "goodmorning":
                    assert ex["reps"] == 5, f"Goodmorning should have 5 reps, got: {ex['reps']}"

    def test_slash_load_32_40kg_no_40kg_residue(self):
        """Bug fix: (32/40kg)6 Press should NOT leave '40kg)' in name."""
        parsed = parse_reddit_post(GOLDEN_SESSION_15["title"])

        for block in parsed["blocks"]:
            for ex in block["exercises"]:
                name = ex["exercise_name"].lower()
                assert "40kg)" not in name, f"Name should not contain '40kg)': {name}"
                assert "(" not in name, f"Name should not contain '(' parentheses: {name}"

    def test_slash_load_32_40kg_press_has_reps(self):
        """Bug fix: Press from (32/40kg)6 Press should have 6 reps."""
        parsed = parse_reddit_post(GOLDEN_SESSION_15["title"])

        presses = [
            ex
            for block in parsed["blocks"]
            for ex in block["exercises"]
            if ex["exercise_name"].lower() == "press" and ex.get("reps") == 6
        ]

        assert len(presses) > 0, "Should extract press with 6 reps"

    def test_fractional_reps_1_5_push_press(self):
        """Bug fix: '1.5 Push Press' should preserve 1.5 reps (not None)."""
        parsed = parse_reddit_post(GOLDEN_SESSION_16["title"])

        push_presses = [
            ex
            for block in parsed["blocks"]
            for ex in block["exercises"]
            if "push press" in ex["exercise_name"].lower()
        ]

        assert len(push_presses) > 0, "Should extract Push Press"

        found_1_5 = False
        for pp in push_presses:
            if pp["reps"] == 1.5:
                found_1_5 = True
                break

        assert found_1_5, f"Should preserve 1.5 reps, got: {[pp['reps'] for pp in push_presses]}"

    def test_no_parentheses_in_exercise_names(self):
        """No exercise name should contain parentheses or embedded weight notation."""
        for session in [GOLDEN_SESSION_14, GOLDEN_SESSION_15, GOLDEN_SESSION_16]:
            parsed = parse_reddit_post(session["title"])
            for block in parsed["blocks"]:
                for ex in block["exercises"]:
                    name = ex["exercise_name"]
                    assert "(" not in name, f"Name should not contain '(' : {name}"
                    assert ")" not in name, f"Name should not contain ')' : {name}"

    def test_compound_exercises_preserved(self):
        """BU Clean & Press and Kneeling Clean & Press should be preserved as compounds."""
        parsed16 = parse_reddit_post(GOLDEN_SESSION_16["title"])
        parsed14 = parse_reddit_post(GOLDEN_SESSION_14["title"])

        all_names_16 = [
            ex["exercise_name"] for block in parsed16["blocks"] for ex in block["exercises"]
        ]
        all_names_14 = [
            ex["exercise_name"] for block in parsed14["blocks"] for ex in block["exercises"]
        ]

        assert any("Bottoms Up Clean & Press" in n for n in all_names_14), (
            f"Should preserve BU Clean & Press: {all_names_14}"
        )
        assert any("Bottoms Up Clean & Press" in n for n in all_names_16), (
            f"Should preserve BU Clean & Press: {all_names_16}"
        )
        assert any("Kneeling Clean & Press" in n for n in all_names_16), (
            f"Should preserve Kneeling Clean & Press: {all_names_16}"
        )

    def test_parser_artifacts_total(self):
        """Parser should produce 38 exercises across 3 sessions (vs 40 before fixes)."""
        total = 0
        for session in [GOLDEN_SESSION_14, GOLDEN_SESSION_15, GOLDEN_SESSION_16]:
            parsed = parse_reddit_post(session["title"])
            total += sum(len(b["exercises"]) for b in parsed["blocks"])

        assert total == 38, f"Should produce 38 exercises, got: {total}"

    def test_slash_load_press_is_standalone(self):
        """(32/40kg)6 Press → standalone 'press' (not orphan). Residue is tested separately."""
        parsed = parse_reddit_post(GOLDEN_SESSION_15["title"])
        slash_block = parsed["blocks"][3]
        names = [ex["exercise_name"].lower() for ex in slash_block["exercises"]]

        assert "press" in names, f"Should have press: {names}"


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
    print(f"\nExercises ({parsed['stats']['total_exercises']} total):")

    for block in parsed["blocks"]:
        for ex in block["exercises"]:
            print(
                f"  - {ex['exercise_name']}: {ex['reps']} reps @ {ex['load_kg']}kg "
                f"(confidence: {ex['confidence']:.2f})"
            )

    print(f"\nRejected ({parsed['stats']['rejected']}):")
    for rej in parsed.get("rejected_tokens", []):
        print(f"  - {rej['raw_text']} (reason: {'noise' if rej['is_noise'] else 'unresolved'})")

    assert parsed["stats"]["total_exercises"] >= 4
    assert parsed["stats"]["rejected"] >= 0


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
        print(f"  Blocks: {parsed['stats']['total_blocks']}")
        print(f"  Exercises: {parsed['stats']['total_exercises']}")
        print(f"  Rejected tokens: {parsed['stats']['rejected']}")

        for block in parsed["blocks"]:
            if block["exercises"]:
                print(f"  [{block['label']} {block['type']}]")
                for ex in block["exercises"][:3]:
                    print(f"    - {ex['exercise_name']} ({ex['reps']} reps)")
                if len(block["exercises"]) > 3:
                    print(f"    ... and {len(block['exercises']) - 3} more")

    print("\n" + "=" * 60)
