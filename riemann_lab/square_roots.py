"""Canonical square roots in a fixed prime field, with reusable Tonelli–Shanks setup."""

from collections.abc import Iterable
from dataclasses import dataclass, field

from sympy import isprime


@dataclass(frozen=True, slots=True)
class PrimeField:
    """Accept primes below 2**64, the definitive range of SymPy's isprime."""

    p: int
    _odd: int = field(init=False, repr=False)
    _powers: tuple[int, ...] = field(init=False, repr=False)

    def __post_init__(self):
        p = self.p
        if type(p) is not int or not 2 <= p < 2**64 or not isprime(p):
            raise ValueError("p must be a prime integer below 2**64")
        odd = p - 1
        s = 0
        while odd % 2 == 0:
            odd //= 2
            s += 1
        powers = []
        if s >= 2:
            # For prime p >= 5, the published GRH bound is (ln p)^2.
            # bit_length(p)^2 is an integer upper bound. Check the witness directly.
            for z in range(2, min(p - 1, p.bit_length() ** 2) + 1):
                if pow(z, (p - 1) // 2, p) == p - 1:
                    break
            else:
                raise ArithmeticError("No non-residue inside the research search bound")
            power = pow(z, odd, p)
            for _ in range(s):
                powers.append(power)
                power = power * power % p
        object.__setattr__(self, "_odd", odd)
        object.__setattr__(self, "_powers", tuple(powers))

    def sqrt(self, value: int) -> int | None:
        """Return the smaller root, or None if the value has no root modulo p."""
        if type(value) is not int:
            raise TypeError("value must be an integer")
        p = self.p
        a = value % p
        if a <= 1:
            return a
        if p % 4 == 3:
            root = pow(a, (p + 1) // 4, p)
            if root * root % p != a:
                return None
        else:
            # Repeated squaring finds the order 2^i of the remainder.
            # A non-square starts with full order 2^s.
            remainder = pow(a, self._odd, p)
            root = pow(a, (self._odd + 1) // 2, p)
            s = len(self._powers)
            remaining = s
            while remainder != 1:
                probe = remainder
                for i in range(1, remaining):
                    probe = probe * probe % p
                    if probe == 1:
                        break
                else:
                    return None
                index = s - i - 1
                root = root * self._powers[index] % p
                remainder = remainder * self._powers[index + 1] % p
                remaining = i
        if root * root % p != a:
            raise ArithmeticError("Root verification failed")
        return min(root, p - root)

    def sqrt_many(self, values: Iterable[int]) -> list[int | None]:
        """Solve each input using this field's fixed setup."""
        return [self.sqrt(value) for value in values]
