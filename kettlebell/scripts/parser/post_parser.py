"""
LEGACY MODULE — post_parser.py

This module uses exercise_normalizer.MOVEMENT_PATTERN_MAP which has an older
vocabulary (press, push, core, cardio, mixed). NOT AUTHORITATIVE for Reddit.

Authoritative path for Reddit: integrate_reddit_data.py → map_movement_pattern()
If this module is ever used for Reddit integrations, it MUST be migrated first.
"""

import logging
import re
from datetime import datetime
from typing import Any, TypedDict, cast

from .exercise_normalizer import (
    get_implement_type,
    get_movement_pattern,
    normalize_exercise_name,
)
from .load_parser import normalize_kg, parse_load
from .volume_calculator import (
    calculate_system_load,
    calculate_volume_load,
    parse_sets_reps,
    parse_time_duration,
    parse_total_reps,
    should_include_in_volume,
)

logger = logging.getLogger(__name__)


class ExerciseResult(TypedDict):
    """Parsed exercise data from a single line."""

    exercise_name_raw: str
    exercise_name_canonical: str
    confidence: str
    movement_pattern: str | None
    role_in_session: str
    implement_type: str | None
    load_raw: str | None
    external_load_per_rep_kg: float | None
    bodyweight_load_kg_raw: None
    system_load_per_rep_kg: float | None
    sets: int | None
    reps_per_set_raw: str | None
    total_reps_raw: str | None
    total_reps_num: int | None
    count_type: str
    time_under_work_raw: str | None
    volume_load_external_kg: float | None
    volume_load_system_kg: float | None
    include_in_volume_calc: int
    performance_outcome_raw: None
    notes_raw: None


class ParsedPost(TypedDict):
    """Parsed result from a single Reddit post."""

    session_date_raw: str
    session_type_raw: str
    reddit_url: str
    scraped_at: str
    blocks: list[dict[str, Any]]


def extract_date_from_title(title: str) -> str | None:
    patterns = [
        (r"(\d{4})[/\-.](\d{1,2})[/\-.](\d{1,2})", "ymd"),
        (r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})", "dmy"),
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
            except (ValueError, IndexError) as e:
                logger.debug(f"Date parse attempt failed for '{fmt}': {e}")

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


def parse_exercise_line(line: str) -> ExerciseResult | None:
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

    return cast(
        ExerciseResult,
        {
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
            "performance_outcome_raw": None,
            "notes_raw": None,
        },
    )


def parse_post(post_data: dict[str, Any]) -> ParsedPost:
    title = post_data.get("title", "")
    content = post_data.get("content", "")
    url = post_data.get("permalink", "")

    session_date = extract_date_from_title(title) or extract_date_from_title(content) or ""
    session_type = extract_session_type(title)

    exercises = []

    if "➕" in title:
        parts = title.split("➕")
        for part in parts[1:]:
            ex_data = parse_exercise_line(part.strip())
            if ex_data:
                exercises.append(ex_data)

    if not exercises:
        lines = content.split("\n")
        for line in lines:
            line = line.strip()
            if not line:
                continue
            ex_data = parse_exercise_line(line)
            if ex_data:
                exercises.append(ex_data)

    blocks = []
    if exercises:
        blocks.append(
            {
                "label": "Main",
                "type": "main",
                "exercises": exercises,
            }
        )

    return cast(
        ParsedPost,
        {
            "session_date_raw": session_date,
            "session_type_raw": session_type,
            "reddit_url": url,
            "scraped_at": datetime.now().isoformat(),
            "blocks": blocks,
        },
    )


def parse_posts(posts: list[dict[str, Any]]) -> list[ParsedPost]:
    return [parse_post(post) for post in posts]
