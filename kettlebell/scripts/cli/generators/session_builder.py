"""Session builder orchestrator."""

from scripts.cli.exceptions import WeightValidationError
from scripts.cli.generators.accessory import generate_accessory
from scripts.cli.generators.block_a import generate_block_a
from scripts.cli.generators.block_b import generate_block_b
from scripts.cli.models.enums import DayType, Emphasis
from scripts.cli.models.session import ValidSession
from scripts.cli.models.weights import HeavyWeight, PairWeight, SingleWeight
from scripts.db.connection import get_connection


def _validate_weights(pair: int, single: int, heavy: int) -> None:
    """Validate that weights follow logical progression.

    Args:
        pair: Weight for double kettlebell work
        single: Weight for single kettlebell work
        heavy: Weight for heavy squats/marches

    Raises:
        WeightValidationError: If weights don't follow pair <= single <= heavy
    """
    if not (pair <= single <= heavy):
        raise WeightValidationError(pair=pair, single=single, heavy=heavy)


def build_session(
    title: str,
    day_type: DayType,
    emphasis: Emphasis,
    pair_weight: int,
    single_weight: int,
    heavy_weight: int,
    rounds: int | None = None,
    rest_seconds: int | None = None,
) -> ValidSession:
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
        ValidSession with all blocks guaranteed present

    Raises:
        ValueError: If session structure is invalid
    """
    # Validate weights progression
    _validate_weights(
        pair=pair_weight,
        single=single_weight,
        heavy=heavy_weight,
    )

    # Construct branded types
    pw = PairWeight(pair_weight)
    sw = SingleWeight(single_weight)
    hw = HeavyWeight(heavy_weight)

    with get_connection() as conn:
        # Build all blocks
        block_a = generate_block_a(
            conn=conn,
            day_type=day_type,
            pair_weight=pair_weight,
            rounds=rounds,
            rest_seconds=rest_seconds,
        )
        accessory = generate_accessory(conn=conn, emphasis=emphasis)
        block_b = generate_block_b(
            conn=conn,
            emphasis=emphasis,
            single_weight=single_weight,
            heavy_weight=heavy_weight,
        )

    # Construct validated session directly
    return ValidSession(
        title=title,
        day_type=day_type,
        emphasis=emphasis,
        pair_weight=pw,
        single_weight=sw,
        heavy_weight=hw,
        block_a=block_a,
        accessory=accessory,
        block_b=block_b,
    )
