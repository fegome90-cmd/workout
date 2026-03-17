"""Domain models for workout sessions."""

from dataclasses import dataclass
from typing import Literal

from .enums import DayType, Emphasis


@dataclass(frozen=True)
class Exercise:
    """Un ejercicio individual."""

    name: str
    reps: int
    sets: int = 1
    load_kg: int | None = None
    notes: str = ""


@dataclass(frozen=True)
class Block:
    """Un bloque de trabajo (A, Accessory, o B)."""

    name: str
    block_type: Literal["main", "accessory", "finisher"]
    exercises: tuple[Exercise, ...]
    rounds: int = 1
    rest_seconds: int = 0

    def total_reps(self) -> int:
        """Calculate total reps for this block."""
        return sum(ex.reps * ex.sets for ex in self.exercises) * self.rounds


@dataclass
class Session:
    """A complete workout session."""

    title: str
    day_type: DayType
    emphasis: Emphasis
    pair_weight: int
    single_weight: int
    heavy_weight: int
    block_a: Block | None = None
    accessory: Block | None = None
    block_b: Block | None = None

    def validate(self) -> None:
        """Validate session structure.

        Raises:
            ValueError: If session structure is invalid.
        """
        if self.block_a is None:
            raise ValueError("Block A is required")
        if len(self.block_a.exercises) != 4:
            raise ValueError(
                f"Block A must have exactly 4 exercises, got {len(self.block_a.exercises)}"
            )
        if self.accessory is None:
            raise ValueError("Accessory block is required")
        if self.block_b is None:
            raise ValueError("Block B is required")

    def is_complete(self) -> bool:
        """Check if session has all required blocks."""
        return all([
            self.block_a is not None,
            self.accessory is not None,
            self.block_b is not None,
        ])

    def total_volume(self) -> int:
        """Calculate total reps for the session."""
        total = 0
        for block in [self.block_a, self.accessory, self.block_b]:
            if block:
                total += block.total_reps()
        return total
