"""Miller's test with explicit GRH-dependent stopping bounds.

The algorithm and Bach bound predate the reported 2026 proof. We implement
their consequences; we do not verify that proof or formalize this Python code.
See docs/MATHEMATICS.md for the source and assumption boundary.
"""

from dataclasses import dataclass
from math import isqrt
from typing import Iterable


SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
GRH_ASSUMPTION = "GRH for Dirichlet L-functions; literature-to-code link not formalized"


@dataclass(frozen=True)
class Result:
    n: int
    algorithm: str
    verdict: str
    bases_tested: int = 0
    base_limit: int = 0
    witness: int | None = None
    factor: int | None = None
    assumption: str | None = None

    @property
    def classified_as_prime(self) -> bool | None:
        """A classification for comparisons, preserving uncertainty in verdict."""
        if self.verdict == "inconclusive":
            return None
        return self.verdict in {"prime", "prime_under_grh", "probable_prime"}


def _integer(n: int) -> None:
    if type(n) is not int:
        raise TypeError("Use a Python integer; floats and booleans are not accepted")


def _precheck(n: int, algorithm: str) -> Result | None:
    _integer(n)
    if n < 2:
        return Result(n, algorithm, "not_prime")
    for p in SMALL_PRIMES:
        if n == p:
            return Result(n, algorithm, "prime")
        if n % p == 0:
            return Result(n, algorithm, "composite", factor=p)
    root = isqrt(n)
    if root * root == n:
        return Result(n, algorithm, "composite", factor=root)
    return None


def _decompose(n: int) -> tuple[int, int]:
    """Write n-1 = d * 2**s with d odd, for an odd n > 2."""
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    return d, s


def _passes_round(n: int, base: int, d: int, s: int) -> bool:
    x = pow(base, d, n)
    if x in (1, n - 1):
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def grh_base_limit(n: int, bound: str = "rational") -> int:
    """Integer-only upper bound on 2*(ln n)**2, capped at n-2.

For b=n.bit_length(), ln(n) < b*ln(2) < 25*b/36.
The rational variant uses ceil(625*b*b/648). See the short derivation
in docs/MATHEMATICS.md. Both variants deliberately round upward.
"""
    _integer(n)
    if n < 3:
        raise ValueError("A base limit requires n >= 3")
    b = n.bit_length()
    if bound == "conservative":
        limit = 2 * b * b
    elif bound == "rational":
        limit = (625 * b * b + 647) // 648
    else:
        raise ValueError("bound must be 'conservative' or 'rational'")
    return min(n - 2, limit)


def miller_grh(n: int, *, bound: str = "rational", max_bases: int = 25_000) -> Result:
    """Check every integer base 2..limit; exhaustion is GRH-dependent.

A failed round or a factor proves compositeness without GRH. Running out of
the work budget returns 'inconclusive', never a primality claim.
"""
    if bound not in {"conservative", "rational"}:
        raise ValueError("Unknown bound")
    _integer(max_bases)
    if max_bases < 0:
        raise ValueError("max_bases must be nonnegative")
    algorithm = f"miller_grh_{bound}"
    preliminary = _precheck(n, algorithm)
    if preliminary is not None:
        return preliminary
    limit = grh_base_limit(n, bound)
    d, s = _decompose(n)
    count = 0
    for base in range(2, limit + 1):
        if count >= max_bases:
            return Result(n, algorithm, "inconclusive", count, limit, assumption=GRH_ASSUMPTION)
        count += 1
        if not _passes_round(n, base, d, s):
            return Result(n, algorithm, "composite", count, limit, witness=base)
    return Result(n, algorithm, "prime_under_grh", count, limit, assumption=GRH_ASSUMPTION)


def fixed_base_screen(n: int, bases: Iterable[int] = (2, 3, 5, 7, 11, 13, 17)) -> Result:
    """A fast screen, intentionally NOT advertised as a general primality proof.

These bases are fixed, not independently sampled; no random-round error
probability is attached to this experiment.
"""
    chosen = tuple(bases)
    if not chosen:
        raise ValueError("At least one base is required")
    for base in chosen:
        _integer(base)
        if base < 2:
            raise ValueError("Bases must be >= 2")
    algorithm = "fixed_base_screen"
    preliminary = _precheck(n, algorithm)
    if preliminary is not None:
        return preliminary
    d, s = _decompose(n)
    count = 0
    for base in chosen:
        reduced = base % n
        if reduced in (0, 1, n - 1):
            continue
        count += 1
        if not _passes_round(n, reduced, d, s):
            return Result(n, algorithm, "composite", count, witness=reduced)
    return Result(n, algorithm, "probable_prime", count)
