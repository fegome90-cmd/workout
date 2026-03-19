"""
Reddit Workout Parser v3 - Multi-stage parser for complex Reddit workout titles.

Changes from v2:
- Stage 2: Each ➕ segment becomes a SEPARATE BLOCK (not collapsed into one)
- Stage 3: Expand abbreviations BEFORE splitting by & or /
- Stage 3: Parse embedded weights in exercise names (e.g., "Bar Dips 2+40kg", "Chin Up(100kg)5")
- Stage 4: Infer block_type from structure (main circuit vs accessory)

Fail-closed principle: uncertain tokens go to raw/unresolved, not promoted.
"""

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, cast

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
    "bread",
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
}

# Abbreviation expansions - order matters (expand compound before single)
ABBREVIATIONS = {
    # Compound abbreviations (expand these FIRST)
    "c&p": "Clean and Press",
    "fsq": "Front Squat",
    "oapu": "One Arm Push Up",
    # Single word abbreviations
    "pu": "Pull Up",
    "bp": "Bench Press",
    "bu": "Bottoms Up",
}

# Compound exercises that use & or / as part of the name (NOT as separators).
# These must be protected BEFORE any split by & or /.
# Key: full phrase to protect. Value: placeholder token used during split phase.
PROTECT_COMPOUNDS = {
    # BU Clean variations
    "bu clean & press": "\x00COMPOUND_A\x00",
    "bottoms up clean & press": "\x00COMPOUND_A\x00",
    # Kneeling Clean variations
    "kneeling clean & press": "\x00COMPOUND_B\x00",
    # Ring circuit (uses / as separator but part of ring circuit name)
    "ring plank/oapu/pu": "\x00COMPOUND_C\x00",
}

# Placeholder → restore mapping
COMPOUND_RESTORE = {v: k for k, v in PROTECT_COMPOUNDS.items()}

# Valid exercise patterns
VALID_EXERCISE_PATTERNS = [
    r"(swings?|cleans?|press|snatch|jerks?|squats?|rows?|dips?|halos?|extensions?)",
    r"(deadlifts?|goodmorning|shrugs?|picks?|push\s*ups?|pull\s*ups?|chin\s*ups?|planks?)",
    r"(fsq|front\s*squats?|oapu|one\s*arm\s*push\s*ups?)",
]


@dataclass
class ParseResult:
    """Result of parsing a single exercise unit."""

    raw_text: str
    exercise_name: str | None = None
    canonical_name: str | None = None
    load_kg: float | None = None
    reps: int | float | None = None
    sets: int | None = None
    confidence: float = 0.0
    is_noise: bool = False
    unresolved: bool = False
    block_hint: str = "main"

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
            "block_hint": self.block_hint,
        }


@dataclass
class SessionMetadata:
    """Extracted session-level metadata."""

    date_raw: str = ""
    session_type: str = "general"
    main_load: str = ""
    title_remainder: str = ""
    non_training_tail: list[str] = field(default_factory=list)


# === STAGE 1: SESSION SEGMENTATION ===
def segment_session(title: str) -> SessionMetadata:
    """Extract session-level metadata from title."""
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


def protect_compounds(text: str) -> str:
    for phrase, placeholder in PROTECT_COMPOUNDS.items():
        text = text.lower().replace(phrase, placeholder)
    return text


def restore_compounds(text: str) -> str:
    if "\x00" not in text:
        return text
    for placeholder, phrase in COMPOUND_RESTORE.items():
        escaped = re.escape(placeholder)
        if re.search(escaped, text, re.IGNORECASE):
            return phrase.title()
    return text


def strip_malformed_prefixes(text: str) -> str:
    text = re.sub(r"\((\d+)kg\)(\d+)", r"(\1kg) \2 ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def expand_text(text: str) -> str:
    for abbrev, expansion in sorted(ABBREVIATIONS.items(), key=lambda x: -len(x[0])):
        text = re.sub(rf"\b{re.escape(abbrev)}\b", expansion, text, flags=re.IGNORECASE)
    return text


def extract_load_from_prefix(text: str) -> dict[str, Any] | None:
    match = re.match(r"\(([\dx]+(?:/[\dx]+)*)(\d*)kg(?:\s+BW)?\)", text)
    if match:
        content = match.group(1)
        weight = match.group(2)
        is_ranged = "/" in content
        first_val = content.split("/")[0]
        if "x" in first_val:
            bells = int(first_val.replace("x", ""))
            kg = int(weight) if weight else 0
            return {
                "bells": bells,
                "kg_per_bell": kg,
                "total_kg": bells * kg,
                "is_bodyweight": "BW" in text,
                "is_ranged": is_ranged,
                "load_raw": match.group(1) + "kg",
            }
        else:
            kg = int(first_val) if first_val else 0
            return {
                "bells": 1,
                "kg_per_bell": kg,
                "total_kg": kg,
                "is_bodyweight": "BW" in text,
                "is_ranged": is_ranged,
                "load_raw": match.group(1) + "kg",
            }
    return None


def parse_embedded_weight(text: str) -> tuple[str, float | None, float | None]:
    name = text.strip()
    reps = None
    load_kg = None

    match = re.search(r"\((\d+)kg\)\s*(\d+)\s+([a-zA-Z]+)\b", name)
    if match:
        exercise_after = match.group(3).lower()
        reps = int(match.group(2))
        return exercise_after, reps, load_kg

    match = re.match(r"(.+?)\s+(\d+\+\d+)kg\s*$", name)
    if match:
        name = match.group(1).strip()
        load_kg = None
        return name, reps, load_kg

    match = re.match(r"(.+?)\s+(\d+)\s*$", name)
    if match:
        name = match.group(1).strip()
        reps = int(match.group(2))
        return name, reps, load_kg

    match = re.match(r"\d+kg\)(.+)", name)
    if match:
        rest = match.group(1).strip()
        return parse_embedded_weight(rest)

    return name, reps, load_kg


# === STAGE 2: BLOCK SEGMENTATION ===
def detect_blocks(text: str) -> list[dict[str, Any]]:
    """
    Split text into BLOCKS based on ➕ delimiter.

    Each ➕ segment becomes a separate block with its own load and type.
    Block type inference:
    - First segment with "X<n>" (rounds) = main circuit
    - Segments with load prefix = accessory
    - Segments with explicit hint (finisher, accessory) = that type
    """
    blocks = []

    # Split by ➕ delimiter
    segments = text.split("➕")

    for i, segment_text in enumerate(segments):
        segment_text = segment_text.strip()
        if not segment_text:
            continue

        block = {
            "index": i,
            "raw": segment_text,
            "block_hint": "accessory",  # Default until proven otherwise
            "is_main_circuit": False,
            "raw_text": segment_text,  # Keep original for exercise extraction
        }

        # Extract load prefix if present
        load_info = extract_load_from_prefix(segment_text)
        if load_info:
            block["load"] = load_info

        # Detect main circuit: has X<n> for rounds (before removing load prefix)
        rounds_match = re.search(r"X(\d+)[\s-]*", segment_text)
        if rounds_match:
            block["is_main_circuit"] = True
            block["block_hint"] = "main"
            block["rounds"] = int(rounds_match.group(1))

        # Detect explicit block hints
        lower = segment_text.lower()
        if any(x in lower for x in ["accessory", "finisher", "burnout"]):
            block["block_hint"] = "accessory"
        elif any(x in lower for x in ["warmup", "prep", "mobility"]):
            block["block_hint"] = "prep"

        # First segment defaults to main circuit
        if i == 0 and block["block_hint"] == "accessory":
            block["block_hint"] = "main"

        block["text"] = segment_text
        blocks.append(block)

    return blocks


# === STAGE 3: EXERCISE UNIT EXTRACTION ===
def extract_exercise_units(block: dict[str, Any]) -> list[ParseResult]:
    """Extract individual exercise units from a block."""
    results = []
    text = block["text"]
    block_hint = block.get("block_hint", "accessory")
    load_info = block.get("load")
    rounds = block.get("rounds", 1)

    text = re.sub(r"^\([\dx]+(?:/[\dx]+)*\d*kg(?:\s+BW)?\)\s*", "", text)
    text = re.sub(r"X\d+[\s-]*", "", text)
    text = re.sub(r"[\s-]*\d+\s*total\s*reps", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*-\s*", " ", text)
    text = expand_text(text)
    text = strip_malformed_prefixes(text)
    text = protect_compounds(text)
    parts = re.split(r",\s*|\s+&\s+|\s*/\s*", text)

    for part in parts:
        part = part.strip(" \t")
        if not part or len(part) < 2:
            continue
        if re.match(r"[\x00-\x1f]*COMPOUND_", part):
            match = re.match(r"[\x00-\x1f]*(COMPOUND_[A-Z]+)[\x00-\x1f]*", part)
            if match:
                placeholder_name = "\x00" + match.group(1) + "\x00"
                if placeholder_name in COMPOUND_RESTORE:
                    result = ParseResult(
                        raw_text=restore_compounds(placeholder_name),
                        block_hint=block_hint,
                        sets=rounds,
                    )
                    match2 = re.match(r"(\d+(?:\.\d+)?)\s+(.+)", part)
                    if match2:
                        result.reps = float(match2.group(1))
                    results.append(result)
                    continue

        result = ParseResult(
            raw_text=part,
            block_hint=block_hint,
            sets=rounds,
        )

        clean_name, parsed_reps, embedded_load = parse_embedded_weight(part)

        malformed_match = re.search(r"\((\d+)kg\)\s*(\d+)\s+([a-zA-Z]+)\b", part)
        if malformed_match:
            exercise_after = malformed_match.group(3).lower()
            reps = int(malformed_match.group(2))
            rest_before = part[: malformed_match.start()].strip()
            rest_after = part[malformed_match.end() :].strip()
            if exercise_after:
                mal_result = ParseResult(
                    raw_text=malformed_match.group(0),
                    exercise_name=exercise_after,
                    block_hint=block_hint,
                    sets=rounds,
                    reps=reps,
                )
                if load_info and not load_info.get("is_bodyweight"):
                    mal_result.load_kg = load_info.get("total_kg")
                results.append(mal_result)
            if rest_before:
                before_result = ParseResult(
                    raw_text=rest_before, block_hint=block_hint, sets=rounds
                )
                clean_b, parsed_b, _ = parse_embedded_weight(rest_before)
                match_b = re.match(r"(\d+(?:\.\d+)?)\s+(.+)", clean_b)
                if match_b:
                    before_result.reps = float(match_b.group(1))
                    before_result.exercise_name = restore_compounds(match_b.group(2).strip())
                else:
                    before_result.exercise_name = restore_compounds(clean_b)
                results.append(before_result)
            if rest_after:
                sub_parts = re.split(r",\s*|\s+&\s+|\s*/\s*", rest_after)
                for sp in sub_parts:
                    sp = sp.strip(" \t")
                    if sp:
                        results.append(ParseResult(raw_text=sp, block_hint=block_hint, sets=rounds))
            continue

        match = re.match(r"(\d+(?:\.\d+)?)\s+(.+)", clean_name)
        if match:
            result.reps = float(match.group(1))
            result.exercise_name = restore_compounds(match.group(2).strip())
        else:
            match = re.match(r"(.+?)[\s-]*(\d+)\s*$", clean_name)
            if match:
                result.exercise_name = restore_compounds(match.group(1).strip())
                result.reps = int(match.group(2))
            else:
                result.exercise_name = restore_compounds(clean_name)

        if embedded_load:
            result.load_kg = embedded_load
        elif load_info and not load_info.get("is_bodyweight"):
            result.load_kg = load_info.get("total_kg")

        results.append(result)

    return results


# === STAGE 4: CLASSIFICATION WITH CONFIDENCE SCORING ===
# Confidence score components (sum ≤ 1.0)
CONF_PATTERN_MATCH = 0.4  # Matches VALID_EXERCISE_PATTERNS regex
CONF_HAS_REPS = 0.3  # Has numeric rep count > 0
CONF_HAS_LOAD = 0.2  # Has embedded weight/load
CONF_NOT_NOISE = 0.1  # Baseline for non-noise tokens
CONFIDENCE_MIN = 0.5  # Below this → unresolved, filtered out


def classify_exercise(result: ParseResult) -> ParseResult:
    """
    Classify exercise and assign confidence score.
    """
    confidence = 0.0
    name = result.exercise_name.lower() if result.exercise_name else ""

    # Check for noise tokens
    if name in NOISE_TOKENS:
        result.is_noise = True
        result.confidence = 0.0
        return result

    # Score: Known exercise pattern
    for pattern in VALID_EXERCISE_PATTERNS:
        if re.search(pattern, name, re.IGNORECASE):
            confidence += CONF_PATTERN_MATCH
            break

    # Score: Has rep count
    if result.reps and result.reps > 0:
        confidence += CONF_HAS_REPS

    # Score: Has load info
    if result.load_kg:
        confidence += CONF_HAS_LOAD

    # Score: Not noise
    confidence += CONF_NOT_NOISE

    # Cap at 1.0
    result.confidence = min(confidence, 1.0)

    # Mark as unresolved if confidence too low
    if result.confidence < 0.5:
        result.unresolved = True

    return result


# === STAGE 5: NOISE FILTERING ===
def filter_results(results: list[ParseResult]) -> tuple[list[ParseResult], list[ParseResult]]:
    """Separate valid exercises from noise/unresolved."""
    valid = [r for r in results if not r.is_noise and not r.unresolved]
    rejected = [r for r in results if r.is_noise or r.unresolved]
    return valid, rejected


# === MAIN PARSER ===
def parse_reddit_post(title: str, content: str = "") -> dict[str, Any]:
    """
    Main entry point: parse a Reddit workout post.

    Returns structured data with BLOCKS (not collapsed into one).
    """
    # Stage 1: Session segmentation
    metadata = segment_session(title)
    logger.debug(
        "Session: %s type=%s load=%s", metadata.date_raw, metadata.session_type, metadata.main_load
    )

    # Stage 2: Block segmentation (each ➕ = separate block)
    blocks_raw = detect_blocks(metadata.title_remainder)

    # Stage 3 & 4: Extract and classify exercises per block
    blocks = []
    all_rejected = []

    for block in blocks_raw:
        units = extract_exercise_units(block)
        classified = [classify_exercise(u) for u in units]
        valid, rejected = filter_results(classified)
        all_rejected.extend(rejected)

        if not valid:
            continue

        block_type = (
            "main" if block.get("is_main_circuit") else block.get("block_hint", "accessory")
        )

        blocks.append(
            {
                "label": f"Block {block['index'] + 1}",
                "type": block_type,
                "exercises": [ex.to_dict() for ex in valid],
                "rounds": block.get("rounds"),
            }
        )

    total_exercises = sum(len(cast("list[dict[str, Any]]", b["exercises"])) for b in blocks)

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
        "rejected_tokens": [r.to_dict() for r in all_rejected],
        "stats": {
            "total_segments": len(blocks_raw),
            "total_blocks": len(blocks),
            "total_exercises": total_exercises,
            "rejected": len(all_rejected),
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
