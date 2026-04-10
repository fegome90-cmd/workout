"""Branded types for weight values.

Prevents mixing PairWeight, SingleWeight, and HeavyWeight at compile-time.
NewType is erased at runtime — zero overhead.
"""

from typing import NewType

PairWeight = NewType("PairWeight", int)
SingleWeight = NewType("SingleWeight", int)
HeavyWeight = NewType("HeavyWeight", int)


def pair_weight(kg: int) -> PairWeight:
    """Construct a PairWeight from raw kilograms."""
    return PairWeight(kg)


def single_weight(kg: int) -> SingleWeight:
    """Construct a SingleWeight from raw kilograms."""
    return SingleWeight(kg)


def heavy_weight(kg: int) -> HeavyWeight:
    """Construct a HeavyWeight from raw kilograms."""
    return HeavyWeight(kg)
