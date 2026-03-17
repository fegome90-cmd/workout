import logging
import re
from datetime import datetime
from typing import Any

from .load_parser import parse_load, normalize_kg

logger = logging.getLogger(__name__)
from .exercise_normalizer import (
    normalize_exercise_name,
    get_movement_pattern,
    get_implement_type,
)
from .volume_calculator import (
    calculate_volume_load,
    calculate_system_load,
    should_include_in_volume,
    parse_total_reps,
    parse_sets_reps,
    parse_time_duration,
)


def extract_date_from_title(title: str) -> str | None:
    patterns = [
        (r"(\d{4})[/\-](\d{1,2})[/\-](\d{1,2})", "ymd"),
        (r"(\d{1,2})[/\-](\d{1,2})[/\-](\d{2,4})", "dmy"),
        (r"([A-Za-z]+)\s+(\d{1,2})[,\s]+(\d{4})", "mdy"),
    ]

    for pattern, fmt in patterns:
        match = re.search(pattern, title)
        if match:
            try:
                g1, g2, g3 = match.group(1), match.group(2), match.group(3)

                if fmt == "ymd":
                    return f"{g1}-{int(g2):02d}-{int(g3):02d}"
                elif fmt == "dmy":
                    first = int(g1)
                    second = int(g2)
                    year = g3
                    if len(year) == 2:
                        year = f"20{year}" if int(year) < 50 else f"19{year}"
                    if first > 12:
                        day = first
                        month = second
                    else:
                        month = first
                        day = second
                    return f"{year}-{month:02d}-{day:02d}"
                elif fmt == "mdy":
                    year = g3
                    return f"{year}-{int(g2):02d}-{int(g1):02d}"
            except (ValueError, IndexError):
                pass

    logger.warning(f"Could not parse date from title: {title[:50]}...")
    return None


def extract_session_type(title: str) -> str:
    title_lower = title.lower()

    if "warmup" in title_lower or "warm-up" in title_lower or "prep" in title_lower:
        return "warmup"
    if "strength" in title_lower or "heavy" in title_lower:
        return "strength"
    if "cond" in title_lower or "conditioning" in title_lower:
        return "conditioning"
    if "technique" in title_lower or "skill" in title_lower:
        return "technique"

    return "general"


def detect_block_label(line: str) -> tuple[str | None, str | None]:
    line_stripped = line.strip()

    block_indicators = [
        (r"^(main|primary|circuit|strength)\s*:?", "main"),
        (r"^(accessory|supplement|auxiliary)\s*:?", "accessory"),
        (r"^(finisher|burnout|end)\s*:?", "finisher"),
        (r"^(warmup|warm-up|warm up)\s*:?", "prep"),
        (r"^(mobility|flow|stretch)\s*:?", "mobility"),
    ]

    for pattern, block_type in block_indicators:
        if re.match(pattern, line_stripped, re.IGNORECASE):
            label = re.sub(pattern, "", line_stripped, flags=re.IGNORECASE).strip(": ").strip()
            return label or block_type, block_type

    return None, None


def parse_exercise_line(line: str) -> dict[str, Any] | None:
    line = line.strip()
    if not line or len(line) < 3:
        return None

    exercise_pattern = r"^([A-Za-z\s&]+(?:and|&)\s*[A-Za-z\s]+|[A-Za-z]+(?:\s+[A-Za-z]+)?)\s+(.+)"
    match = re.match(exercise_pattern, line)

    if not match:
        return None

    exercise_name_raw = match.group(1).strip()
    rest = match.group(2).strip()

    canonical = normalize_exercise_name(exercise_name_raw)

    load_raw = None
    for load_pattern in [
        r"(\d+\s*[xX]\s*\d+\s*kg)",
        r"(\+\s*\d+\s*kg)",
        r"(\d+\s*kg)",
        r"(\d+\s*lbs)",
    ]:
        load_match = re.search(load_pattern, rest)
        if load_match:
            load_raw = load_match.group(1)
            break

    load = parse_load(load_raw) if load_raw else None
    external_load_kg = normalize_kg(load.value, load.unit) if load else None

    sets, reps_raw = parse_sets_reps(rest)

    total_reps_raw = None
    for reps_pattern in [r"(\d+)\s*reps?", r"(\d+)\s*r(?:\s|$)", r"(\d+)\s*x\s*\d+"]:
        reps_match = re.search(reps_pattern, rest, re.IGNORECASE)
        if reps_match:
            total_reps_raw = reps_match.group(1)
            break

    total_reps_num = parse_total_reps(total_reps_raw) if total_reps_raw else None

    time_raw = parse_time_duration(rest)

    include_in_volume = should_include_in_volume(canonical)

    volume_external = calculate_volume_load(external_load_kg, total_reps_num, include_in_volume)
    system_load = calculate_system_load(external_load_kg, None)

    return {
        "exercise_name_raw": exercise_name_raw,
        "exercise_name_canonical": canonical,
        "confidence": "high" if canonical != exercise_name_raw.lower() else "medium",
        "movement_pattern": get_movement_pattern(canonical),
        "role_in_session": "main_circuit",
        "implement_type": get_implement_type(canonical),
        "load_raw": load_raw,
        "external_load_per_rep_kg": external_load_kg,
        "bodyweight_load_kg_raw": None,
        "system_load_per_rep_kg": system_load,
        "sets": sets,
        "reps_per_set_raw": reps_raw,
        "total_reps_raw": total_reps_raw,
        "total_reps_num": total_reps_num,
        "count_type": "time_duration" if time_raw else "total_reps",
        "time_under_work_raw": time_raw,
        "volume_load_external_kg": volume_external,
        "volume_load_system_kg": calculate_volume_load(
            system_load, total_reps_num, include_in_volume
        ),
        "include_in_volume_calc": 1 if include_in_volume else 0,
    }


def parse_post(post_data: dict[str, Any]) -> dict[str, Any]:
    title = post_data.get("title", "")
    content = post_data.get("content", "")
    url = post_data.get("permalink", "")
    created = post_data.get("created", "")

    session_date = extract_date_from_title(title) or extract_date_from_title(content) or ""
    session_type = extract_date_from_title(title)

    lines = content.split("\n")
    blocks = []
    current_block = None
    block_exercises = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        label, block_type = detect_block_label(line)

        if label or block_type:
            if current_block and block_exercises:
                blocks.append(
                    {
                        "label": current_block.get("label"),
                        "type": current_block.get("type"),
                        "exercises": block_exercises,
                    }
                )

            current_block = {"label": label or block_type, "type": block_type or "mixed"}
            block_exercises = []
            continue

        exercise_data = parse_exercise_line(line)
        if exercise_data:
            block_exercises.append(exercise_data)

    if current_block and block_exercises:
        blocks.append(
            {
                "label": current_block.get("label"),
                "type": current_block.get("type"),
                "exercises": block_exercises,
            }
        )

    return {
        "session_date_raw": session_date,
        "session_type_raw": session_type or extract_session_type(title),
        "reddit_url": url,
        "scraped_at": datetime.now().isoformat(),
        "blocks": blocks,
    }


def parse_posts(posts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [parse_post(post) for post in posts]
