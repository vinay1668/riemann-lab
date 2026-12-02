"""Bound the packed size of lcm(1, ..., n) using the checked Schoenfeld estimate."""

from decimal import Context, Decimal
from fractions import Fraction
from math import floor, isqrt, lcm


def bit_bounds(n: int) -> tuple[int, int]:
    """Inclusive bounds on the unsigned bit length, for positive integer n."""
    if type(n) is not int or n < 1:
        raise ValueError("n must be a positive integer")
    if n < 74:
        bits = lcm(*range(1, n + 1)).bit_length()
        return bits, bits

    # Decimal ln is correctly rounded. Take adjacent representable values
    # before converting to exact rationals so rounding can only widen the range.
    ctx = Context(prec=n.bit_length() // 3 + 20)
    log_two = ctx.ln(Decimal(2))
    lower_two = Fraction(ctx.next_minus(log_two))
    upper_two = Fraction(ctx.next_plus(log_two))
    upper_log_n = Fraction(ctx.next_plus(ctx.ln(Decimal(n))))
    ceiling_root = isqrt(n - 1) + 1
    # pi > 3, hence 24 < 8*pi. The error below is already in base-two units.
    error = ceiling_root * upper_log_n**2 / (24 * lower_two)
    return max(1, floor(n / upper_two - error) + 1), floor(n / lower_two + error) + 1


def size_report(n: int, capacity: int | None = None) -> dict:
    low, high = bit_bounds(n)
    low_bytes, high_bytes = (low + 7) // 8, (high + 7) // 8
    result = {"method": "exact" if n < 74 else "schoenfeld",
              "min_bytes": low_bytes, "max_bytes": high_bytes}
    if capacity is not None:
        if capacity < 0:
            raise ValueError("capacity must be nonnegative")
        if capacity < low_bytes:
            result["verdict"] = "too_large"
        elif capacity >= high_bytes:
            result["verdict"] = "fits"
        else:
            result["verdict"] = "undetermined"
    return result
