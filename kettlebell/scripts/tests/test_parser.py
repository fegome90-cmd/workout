import pytest
from scripts.parser.load_parser import parse_load, normalize_kg
from scripts.parser.exercise_normalizer import (
    normalize_exercise_name,
    get_movement_pattern,
    get_implement_type,
)
from scripts.parser.volume_calculator import (
    should_include_in_volume,
    parse_total_reps,
    calculate_volume_load,
)
from scripts.parser.post_parser import (
    extract_date_from_title,
    detect_block_label,
    parse_exercise_line,
)


class TestLoadParser:
    def test_parse_kg(self):
        load = parse_load("20kg")
        assert load is not None
        assert load.value == 20
        assert load.unit == "kg"

    def test_parse_reps_x_load(self):
        load = parse_load("2x20kg")
        assert load is not None
        assert load.value == 20

    def test_parse_plus_load(self):
        load = parse_load("+40kg")
        assert load is not None
        assert load.value == 40

    def test_parse_lbs(self):
        load = parse_load("100lbs")
        assert load is not None
        assert load.unit == "lbs"

    def test_normalize_kg_from_lbs(self):
        kg = normalize_kg(100, "lbs")
        assert 45 < kg < 46


class TestExerciseNormalizer:
    def test_clean_normalizes(self):
        assert normalize_exercise_name("clean") == "clean"
        assert normalize_exercise_name("Clean and Press") == "clean and press"
        assert normalize_exercise_name("C&P") == "clean and press"

    def test_movement_pattern(self):
        assert get_movement_pattern("clean") == "hinge"
        assert get_movement_pattern("strict press") == "press"
        assert get_movement_pattern("squat") == "squat"

    def test_implement_type(self):
        assert get_implement_type("clean") == "kettlebell_single"
        assert get_implement_type("double snatch") == "kettlebell_double"
        assert get_implement_type("pull-up") == "bodyweight"


class TestVolumeCalculator:
    def test_should_include_in_volume(self):
        assert should_include_in_volume("clean") is True
        assert should_include_in_volume("squat") is True
        assert should_include_in_volume("hold") is False
        assert should_include_in_volume("plank") is False

    def test_parse_total_reps(self):
        assert parse_total_reps("10") == 10
        assert parse_total_reps("10 reps") == 10
        assert parse_total_reps("5.5") == 5.5

    def test_calculate_volume_load(self):
        result = calculate_volume_load(20, 100, True)
        assert result == 2000


class TestPostParser:
    def test_extract_date_from_title(self):
        assert extract_date_from_title("Workout 17/03/26") == "2026-03-17"
        assert extract_date_from_title("2024-01-15 Session") == "2024-01-15"

    def test_detect_block_label(self):
        label, block_type = detect_block_label("Main Circuit:")
        assert label == "Circuit" or block_type == "main"

        label, block_type = detect_block_label("Accessory:")
        assert block_type == "accessory"

    def test_parse_exercise_line(self):
        result = parse_exercise_line("Clean 2x20kg 10 reps")
        assert result is not None
        assert result["exercise_name_raw"] == "Clean"
        assert result["external_load_per_rep_kg"] == 20
        assert result["sets"] == 2
