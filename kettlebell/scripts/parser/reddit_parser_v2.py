"""
Reddit Workout Parser v2 - Multi-stage parser for complex Reddit workout titles.

Design:
- Stage 1: Session segmentation (date, type, main load, body)
- Stage 2: Structural delimiter detection (blocks, separators)
- Stage 3: Exercise unit extraction
- Stage 4: Classification with confidence scoring
- Stage 5: Noise filtering

Fail-closed principle: uncertain tokens go to raw/unresolved, not promoted.
"""

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)

# === STAGE 5: NOISE FILTERING - Explicitly excluded tokens ===
NOISE_TOKENS = {
    # Session metadata (not exercises)
    "practice",
    "training",
    "return",
    "strength",
    "endurance",
    "conditioning",
    "workout",
    "session",
    "daily",
    "bread",  # "Daily Bread" is devotional
    # HTML/markup artifacts from scraping
    "r/kettlebell",
    "buffering",
    "track",
    "fill",
    "stroke",
    "dasharray",
    # Structural markers (not exercises)
    "block",
    "accessory",
    "finisher",
    "warmup",
    "prep",
    "cooldown",
    # Generic terms that only count with context
    "ring",  # Only valid as "Ring Row", "Ring Dip", etc.
}

# Tokens that require context to be valid exercises
CONTEXT_DEPENDENT = {
    "ring": ["row", "dip", "plank", "push", "pull", "muscle"],
    "clean": ["and", "press", "jerk"],  # "Clean" alone is vague
}

# Valid exercise patterns (must match one to be considered an exercise)
VALID_EXERCISE_PATTERNS = [
    r"(swings?|cleans?|press|snatch|jerks?|squats?|rows?|dips?)",
    r"(deadlifts?|goodmorning|halos?|extensions?|shrugs?|picks?)",
    r"(push\s*ups?|pull\s*ups?|chin\s*ups?|planks?)",
    r"(fsq|front\s*squats?|c&p|clean\s*and\s*press)",  # Abbreviations
]


@dataclass
class ParseResult:
    """Result of parsing a single exercise unit."""

    raw_text: str
    exercise_name: str | None = None
    canonical_name: str | None = None
    load_kg: float | None = None
    reps: int | None = None
    sets: int | None = None
    confidence: float = 0.0
    is_noise: bool = False
    unresolved: bool = False
    block_assignment: str = "main"

    def to_dict(self) -> dict[str, Any]:
        return {
            "raw_text": self.raw_text,
            "exercise_name": self.exercise_name,
            "canonical_name": self.canonical_name,
            "load_kg": self.load_kg,
            "reps": self.reps,
            "sets": self.sets,
            "confidence": self.confidence,
            "is_noise": self.is_noise,
            "unresolved": self.unresolved,
            "block_assignment": self.block_assignment,
        }


@dataclass
class SessionMetadata:
    """Extracted session-level metadata."""

    date_raw: str = ""
    session_type: str = "general"
    main_load: str = ""  # e.g., "2x24kg"
    title_remainder: str = ""
    non_training_tail: list[str] = field(default_factory=list)


# === STAGE 1: SESSION SEGMENTATION ===
def segment_session(title: str) -> SessionMetadata:
    """
    Extract session-level metadata from title.

    Format expected:
    DD.MM.YY: SessionType (load) exercises...
    """
    metadata = SessionMetadata()

    # Pattern: DD.MM.YY: at start
    date_match = re.match(r"(\d{1,2})\.(\d{1,2})\.(\d{2})", title)
    if date_match:
        day, month, year = date_match.groups()
        full_year = f"20{year}" if int(year) < 50 else f"19{year}"
        metadata.date_raw = f"{full_year}-{int(month):02d}-{int(day):02d}"

    type_match = re.search(r"\d{2}\.\d{2}\.\d{2}:\s*(\w+)!?", title)
    if type_match:
        metadata.session_type = type_match.group(1).lower()

    # Pattern: Main load in parentheses: (2x24kg), (96kg BW)
    load_match = re.search(r"\(([\dx]+kg(?:\s+BW)?)\)", title)
    if load_match:
        metadata.main_load = load_match.group(1)

    # Extract remainder after date/type prefix
    remainder_match = re.search(r"\d{2}\.\d{2}\.\d{2}:\s*\w+!?\s*(.*)", title)
    if remainder_match:
        metadata.title_remainder = remainder_match.group(1)
    else:
        metadata.title_remainder = title

    return metadata


# === STAGE 2: STRUCTURAL DELIMITER DETECTION ===
def detect_delimiters(text: str) -> list[dict[str, Any]]:
    """
    Split text into segments based on Reddit workout format delimiters.

    Primary delimiter: ➕ (plus sign used by Alyx)
    Secondary: commas for complexes
    """
    segments = []

    # Split by ➕ delimiter
    parts = text.split("➕")

    for i, part in enumerate(parts):
        part = part.strip()
        if not part:
            continue

        segment = {
            "index": i,
            "raw": part,
            "block_hint": "main",
            "has_load_prefix": False,
        }

        # Detect load prefix: (2x24kg), (40kg), (96kg BW)
        if re.match(r"\(\d+x?\d*kg", part):
            segment["has_load_prefix"] = True
            segment["load"] = extract_load_from_prefix(part)

        # Detect block hints in text
        lower = part.lower()
        if any(x in lower for x in ["accessory", "finisher", "burnout"]):
            segment["block_hint"] = "accessory"
        elif any(x in lower for x in ["warmup", "prep", "mobility"]):
            segment["block_hint"] = "prep"

        segments.append(segment)

    return segments


def extract_load_from_prefix(text: str) -> dict[str, Any] | None:
    """Extract load from parenthetical prefix like (2x24kg) or (96kg BW)."""
    match = re.match(r"\((\d+x?)(\d*)kg(?:\s+BW)?\)", text)
    if match:
        prefix, weight = match.groups()
        if "x" in prefix:
            # Format: (2x24kg) = 2 bells of 24kg
            bells = int(prefix.replace("x", ""))
            kg = int(weight) if weight else 0
            return {
                "bells": bells,
                "kg_per_bell": kg,
                "total_kg": bells * kg,
                "is_bodyweight": "BW" in text,
            }
        else:
            # Format: (40kg) or (96kg BW)
            kg = int(prefix) if prefix else 0
            return {
                "bells": 1,
                "kg_per_bell": kg,
                "total_kg": kg,
                "is_bodyweight": "BW" in text,
            }
    return None


# === STAGE 3: EXERCISE UNIT EXTRACTION ===
def extract_exercise_units(segment: dict[str, Any]) -> list[ParseResult]:
    """
    Extract individual exercise units from a segment.

    Handles:
    - Simple: "5 Swings"
    - Complex: "5 Cleans, 5 Press, 5 Jerks, 5 FSQ"
    - With load: "(40kg)6 Snatches"
    """
    results = []
    text = segment["raw"]
    block_hint = segment.get("block_hint", "main")

    # Remove load prefix if present (already captured)
    text = re.sub(r"^\([\dx]+kg(?:\s+BW)?\)\s*", "", text)

    # Pattern: XN- suffix indicating rounds
    rounds_match = re.search(r"X(\d+)[\s-]*", text)
    sets = int(rounds_match.group(1)) if rounds_match else 1

    # Remove total reps suffix
    text = re.sub(r"-\d+\s*total\s*reps", "", text, flags=re.IGNORECASE)
    text = re.sub(r"X\d+", "", text)

    # Split complexes by comma, &, or / (for compound exercises)
    parts = re.split(r",\s*|\s+&\s+|\s*/\s*", text)

    for part in parts:
        part = part.strip()
        if not part or len(part) < 2:
            continue

        result = ParseResult(
            raw_text=part,
            block_assignment=block_hint,
            sets=sets,
        )

        # Try to extract: NUMBER + EXERCISE_NAME
        match = re.match(r"(\d+(?:\.\d+)?)\s+(.+)", part)
        if match:
            count = float(match.group(1))
            name = match.group(2).strip()
            result.reps = int(count)
            result.exercise_name = name
        else:
            # No count prefix - might be rep count suffix
            match = re.match(r"(.+?)[\s-]*(\d+)\s*$", part)
            if match:
                result.exercise_name = match.group(1).strip()
                result.reps = int(match.group(2))
            else:
                result.exercise_name = part

        results.append(result)

    return results


# Abbreviation expansions
ABBREVIATIONS = {
    "pu": "Pull Up",
    "oapu": "One Arm Push Up",
    "fsq": "Front Squat",
    "c&p": "Clean and Press",
    "bp": "Bench Press",
    "bu": "Bottoms Up",
}


def expand_abbreviations(name: str) -> str:
    """Expand common abbreviations in exercise names."""
    words = name.split()
    expanded = []
    for word in words:
        lower = word.lower()
        if lower in ABBREVIATIONS:
            expanded.append(ABBREVIATIONS[lower])
        else:
            expanded.append(word)
    return " ".join(expanded)


# === STAGE 4: CLASSIFICATION WITH CONFIDENCE SCORING ===
def classify_exercise(result: ParseResult, segment_load: dict[str, Any] | None) -> ParseResult:
    """
    Classify exercise and assign confidence score.

    Confidence factors:
    - Name matches known exercise pattern: +0.4
    - Has rep count: +0.3
    - Has load info: +0.2
    - Not in noise list: +0.1
    """
    confidence = 0.0
    name = result.exercise_name.lower() if result.exercise_name else ""

    # Expand abbreviations
    if name in ABBREVIATIONS:
        result.exercise_name = ABBREVIATIONS[name]
        name = result.exercise_name.lower()

    # Check for noise tokens
    if name in NOISE_TOKENS:
        result.is_noise = True
        result.confidence = 0.0
        return result

    # Check for context-dependent tokens
    for token, contexts in CONTEXT_DEPENDENT.items():
        # Only check if token appears as standalone word
        if re.search(r"\b" + token + r"\b", name):
            has_context = any(ctx in name for ctx in contexts)
            if not has_context and len(name.split()) < 2:
                # Token is alone without context - mark as noise
                result.is_noise = True
                result.confidence = 0.0
                return result
            elif has_context:
                # Has valid context, give it bonus confidence
                confidence += 0.2

    # Score: Known exercise pattern
    for pattern in VALID_EXERCISE_PATTERNS:
        if re.search(pattern, name, re.IGNORECASE):
            confidence += 0.4
            break

    # Score: Has rep count
    if result.reps and result.reps > 0:
        confidence += 0.3

    # Score: Has load info (from segment or inferred)
    if segment_load:
        confidence += 0.2
        result.load_kg = segment_load.get("total_kg")

    # Score: Not noise
    confidence += 0.1

    # Cap at 1.0
    result.confidence = min(confidence, 1.0)

    # Mark as unresolved if confidence too low
    if result.confidence < 0.5:
        result.unresolved = True

    return result


# === STAGE 5: NOISE FILTERING (already applied in classify) ===
def filter_results(results: list[ParseResult]) -> tuple[list[ParseResult], list[ParseResult]]:
    """Separate valid exercises from noise/unresolved."""
    valid = [r for r in results if not r.is_noise and not r.unresolved]
    rejected = [r for r in results if r.is_noise or r.unresolved]
    return valid, rejected


# === MAIN PARSER ===
def parse_reddit_post(title: str, content: str = "") -> dict[str, Any]:
    """
    Main entry point: parse a Reddit workout post.

    Returns structured data with exercises, metadata, and rejected tokens.
    """
    # Stage 1: Session segmentation
    metadata = segment_session(title)

    # Stage 2: Delimiter detection
    segments = detect_delimiters(metadata.title_remainder)

    # Stage 3 & 4: Extract and classify exercises
    all_results = []
    for segment in segments:
        units = extract_exercise_units(segment)
        segment_load = segment.get("load")

        for unit in units:
            classified = classify_exercise(unit, segment_load)
            all_results.append(classified)

    # Stage 5: Filter noise
    valid_exercises, rejected = filter_results(all_results)

    # Build blocks
    blocks = []
    if valid_exercises:
        block_exercises = [ex.to_dict() for ex in valid_exercises]
        blocks.append(
            {
                "label": "Main",
                "type": "main",
                "exercises": block_exercises,
            }
        )

    return {
        "session_date_raw": metadata.date_raw,
        "session_type_raw": metadata.session_type,
        "reddit_url": "",
        "scraped_at": datetime.now().isoformat(),
        "metadata": {
            "main_load": metadata.main_load,
            "title_remainder": metadata.title_remainder,
            "non_training_tail": metadata.non_training_tail,
        },
        "blocks": blocks,
        "rejected_tokens": [r.to_dict() for r in rejected],
        "stats": {
            "total_tokens": len(all_results),
            "valid_exercises": len(valid_exercises),
            "rejected": len(rejected),
        },
    }


def parse_reddit_posts(posts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Parse multiple Reddit posts."""
    results = []
    for post in posts:
        parsed = parse_reddit_post(post.get("title", ""), post.get("content", ""))
        parsed["reddit_url"] = post.get("permalink", "")
        results.append(parsed)
    return results
