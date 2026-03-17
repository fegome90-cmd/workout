import re
from .load_parser import parse_load, normalize_kg


EXCLUDED_EXERCISES = {
    "bodyweight",
    "hold",
    "plank",
    "march",
    "bike",
    "cycling",
    "run",
    "running",
    "jog",
    "walk",
    "walking",
}

FRACTIONAL_PATTERNS = {
    r"(\d+)\s*\+\s*(\d+)": lambda m: float(m.group(1)) + 0.5,
    r"(\d+)\s*\.\s*(\d+)": lambda m: float(f"{m.group(1)}.{m.group(2)}"),
    r"(\d+)\s*/\s*(\d+)": lambda m: float(m.group(1)) / float(m.group(2)),
}


def calculate_volume_load(
    external_load_per_rep_kg: float | None,
    total_reps_num: float | None,
    include_in_volume_calc: bool = True,
) -> float | None:
    if not include_in_volume_calc or not external_load_per_rep_kg or not total_reps_num:
        return None
    return external_load_per_rep_kg * total_reps_num


def calculate_system_load(
    external_load_per_rep_kg: float | None,
    bodyweight_load_kg: float | None,
) -> float | None:
    if external_load_per_rep_kg is None and bodyweight_load_kg is None:
        return None
    ext = external_load_per_rep_kg or 0
    bw = bodyweight_load_kg or 0
    return ext + bw


def should_include_in_volume(exercise_name: str) -> bool:
    name_lower = exercise_name.lower()
    for excluded in EXCLUDED_EXERCISES:
        if excluded in name_lower:
            return False
    return True


def parse_total_reps(raw: str) -> float | None:
    if not raw:
        return None

    raw = raw.strip()

    for pattern, converter in FRACTIONAL_PATTERNS.items():
        match = re.search(pattern, raw)
        if match:
            return converter(match)

    num_match = re.search(r"(\d+(?:\.\d+)?)", raw)
    if num_match:
        return float(num_match.group(1))

    return None


def parse_sets_reps(raw: str) -> tuple[int | None, str | None]:
    if not raw:
        return None, None

    raw = raw.strip()

    match = re.search(r"(\d+)\s*x\s*(.+)", raw, re.IGNORECASE)
    if match:
        sets = int(match.group(1))
        reps = match.group(2).strip()
        return sets, reps

    return None, raw


def parse_time_duration(raw: str) -> str | None:
    if not raw:
        return None

    patterns = [
        r"(\d+)\s*(min|minute|minutes)",
        r"(\d+)\s*(sec|second|seconds)",
        r"(\d+):(\d+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, raw, re.IGNORECASE)
        if match:
            return match.group(0)

    return None
