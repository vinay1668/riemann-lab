"""Find an affine basis among equal-length binary fixtures using XOR elimination."""
from collections.abc import Iterable


def select_fixtures(fixtures: Iterable[bytes], width_bytes: int) -> list[bytes]:
    """Keep fixtures in input order when they add rank. Full rank is 8*width_bytes+1.

    Equality on this subset implies equality on the original corpus for two
    affine bit transforms at this fixed length. Only full rank covers all inputs.
    """
    if type(width_bytes) is not int or width_bytes < 0:
        raise ValueError("width_bytes must be a nonnegative integer")
    offset_bit = 1 << (8 * width_bytes)
    pivots: dict[int, int] = {}
    selected = []
    for data in fixtures:
        if not isinstance(data, bytes) or len(data) != width_bytes:
            raise ValueError("all fixtures must be bytes of the specified length")
        row = offset_bit | int.from_bytes(data, "big")
        while row:
            pivot = row.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = row
                selected.append(data)
                break
            row ^= pivots[pivot]
    return selected
