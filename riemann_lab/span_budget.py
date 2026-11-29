"""Conditional finite-rank planning from the Lean proof's IsSpread definition."""

from fractions import Fraction
from math import ceil


def rank_floor(source_dim: int, target_dim: int, spread: Fraction, maps: int) -> int:
    """Lower bound on attainable rank using at most 'maps' complex linear maps."""
    if not 1 <= source_dim <= target_dim:
        raise ValueError("Dimensions must satisfy 1 <= source dimension <= target dimension")
    if spread < 0 or maps < 0:
        raise ValueError("Spread error and map budget must be nonnegative")
    # The guaranteed gain is ceil((limit - rank) / stride), clipped below at 0.
    limit = target_dim * (1 - 2 * spread)
    stride = Fraction(2 * target_dim, source_dim)
    rank = 0
    while maps and rank < limit:
        gain = ceil((limit - rank) / stride)
        # All ranks below this threshold still gain at least this integer.
        threshold = limit - (gain - 1) * stride
        steps = min(maps, ceil((threshold - rank) / gain))
        rank += steps * gain
        maps -= steps
    return rank
