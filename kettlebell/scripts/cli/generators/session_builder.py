"""Session builder orchestrator."""

from scripts.cli.models.enums import DayType, Emphasis
from scripts.cli.models.session import Session
from scripts.cli.generators.block_a import generate_block_a
from scripts.cli.generators.accessory import generate_accessory
from scripts.cli.generators.block_b import generate_block_b


def build_session(
    title: str,
    day_type: DayType,
    emphasis: Emphasis,
    pair_weight: int,
    single_weight: int,
    heavy_weight: int,
    rounds: int | None = None,
    rest_seconds: int | None = None,
) -> Session:
    """Build a complete session with all blocks.

    Args:
        title: Session title
        day_type: Type of training day
        emphasis: Primary emphasis
        pair_weight: Weight for double KB work
        single_weight: Weight for single KB work
        heavy_weight: Heavy weight for squats/marches
        rounds: Override default rounds for Block A
        rest_seconds: Override default rest for Block A

    Returns:
        Complete validated Session

    Raises:
        ValueError: If session structure is invalid
    """
    session = Session(
        title=title,
        day_type=day_type,
        emphasis=emphasis,
        pair_weight=pair_weight,
        single_weight=single_weight,
        heavy_weight=heavy_weight,
    )

    # Build blocks
    session.block_a = generate_block_a(
        day_type=day_type,
        pair_weight=pair_weight,
        rounds=rounds,
        rest_seconds=rest_seconds,
    )
    session.accessory = generate_accessory(emphasis=emphasis)
    session.block_b = generate_block_b(
        emphasis=emphasis,
        single_weight=single_weight,
        heavy_weight=heavy_weight,
    )

    # Validate
    session.validate()

    return session
