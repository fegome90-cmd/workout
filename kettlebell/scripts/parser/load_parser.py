import re
from dataclasses import dataclass
from typing import Any


@dataclass
class Load:
    value: float
    unit: str
    raw: str


def parse_load(raw: str) -> Load | None:
    """Parse load strings like '20kg', '2x20kg', '+40kg', '60kg Barbell'."""
    if not raw:
        return None

    raw = raw.strip()

    # Match patterns: "20kg", "2x20kg", "+40kg", "60 kg"
    patterns = [
        r"(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*(kg|lbs?)",
        r"(\+|-)\s*(\d+(?:\.\d+)?)\s*(kg|lbs?)",
        r"(\d+(?:\.\d+)?)\s*(kg|lbs?)\s*(?:barbell|kettlebell|dumbbell)?",
    ]

    for pattern in patterns:
        match = re.search(pattern, raw, re.IGNORECASE)
        if match:
            groups = match.groups()
            if len(groups) == 3 and groups[0] in ("+", "-"):
                sign = 1 if groups[0] == "+" else -1
                return Load(value=sign * float(groups[1]), unit=groups[2].lower(), raw=raw)
            elif len(groups) >= 2:
                value = float(groups[-2])
                unit = groups[-1].lower()
                return Load(value=value, unit=unit, raw=raw)

    # Try just a number
    num_match = re.search(r"(\d+(?:\.\d+)?)", raw)
    if num_match:
        return Load(value=float(num_match.group(1)), unit="kg", raw=raw)

    return None


def normalize_kg(value: float, unit: str) -> float:
    """Convert load to kg."""
    unit = unit.lower()
    if unit in ("lb", "lbs", "pound", "pounds"):
        return value * 0.453592
    return value
