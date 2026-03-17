"""Enums para tipos de sesión y énfasis."""

from enum import Enum


class DayType(str, Enum):
    """Tipo de capacidad dominante del día."""

    PRACTICE = "practice"
    STRENGTH = "strength"
    STRENGTH_ENDURANCE = "strength-endurance"
    WORK_CAPACITY = "work-capacity"
    DAILY_WORK = "daily-work"


class Emphasis(str, Enum):
    """Énfasis principal del Block B."""

    LEGS = "legs"
    PULLUPS = "pullups"
    DIPS = "dips"
    CORE = "core"
