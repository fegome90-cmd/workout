"""Domain models for workout sessions."""

from dataclasses import dataclass
from typing import Literal

from .enums import DayType, Emphasis
from .weights import HeavyWeight, PairWeight, SingleWeight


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
    """A complete workout session (legacy, kept for backward compat).

    Prefer DraftSession + ValidSession for new code.
    """

    title: str
    day_type: DayType
    emphasis: Emphasis
    pair_weight: PairWeight
    single_weight: SingleWeight
    heavy_weight: HeavyWeight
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

    def complete(self) -> "ValidSession":
        """Convert to ValidSession after validation.

        Raises:
            ValueError: If session is not complete or invalid.
        """
        self.validate()
        # After validate(), blocks are guaranteed non-None
        assert self.block_a is not None
        assert self.accessory is not None
        assert self.block_b is not None
        return ValidSession(
            title=self.title,
            day_type=self.day_type,
            emphasis=self.emphasis,
            pair_weight=self.pair_weight,
            single_weight=self.single_weight,
            heavy_weight=self.heavy_weight,
            block_a=self.block_a,
            accessory=self.accessory,
            block_b=self.block_b,
        )


@dataclass(frozen=True)
class ValidSession:
    """A validated workout session — all blocks guaranteed present.

    Construct via Session.complete() or DraftSession.complete().
    """

    title: str
    day_type: DayType
    emphasis: Emphasis
    pair_weight: PairWeight
    single_weight: SingleWeight
    heavy_weight: HeavyWeight
    block_a: Block
    accessory: Block
    block_b: Block

    def total_volume(self) -> int:
        """Calculate total reps for the session."""
        return (
            self.block_a.total_reps()
            + self.accessory.total_reps()
            + self.block_b.total_reps()
        )
