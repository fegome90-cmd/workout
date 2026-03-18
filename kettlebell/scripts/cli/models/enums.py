"""Enums para tipos de sesión y énfasis."""

from enum import StrEnum


class DayType(StrEnum):
    """Tipo de capacidad dominante del día."""

    PRACTICE = "practice"
    STRENGTH = "strength"
    STRENGTH_ENDURANCE = "strength-endurance"
    WORK_CAPACITY = "work-capacity"
    DAILY_WORK = "daily-work"


class Emphasis(StrEnum):
    """Énfasis principal del Block B."""

    LEGS = "legs"
    PULLUPS = "pullups"
    DIPS = "dips"
    CORE = "core"
