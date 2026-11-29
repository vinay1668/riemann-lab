from decimal import Decimal, localcontext
from math import isqrt
import random
import unittest

from sympy import isprime

from riemann_lab.primality import fixed_base_screen, grh_base_limit, miller_grh


def sieve(limit: int) -> list[bool]:
    """Independent exact oracle; no Miller-Rabin or SymPy involved."""
    flags = [True] * (limit + 1)
    flags[0:2] = [False, False]
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            for multiple in range(p * p, limit + 1, p):
                flags[multiple] = False
    return flags


class PrimalityTests(unittest.TestCase):
    def test_exhaustive_against_independent_sieve(self):
        for n, expected in enumerate(sieve(10_000)):
            for bound in ("conservative", "rational"):
                result = miller_grh(n, bound=bound)
                self.assertEqual(result.classified_as_prime, expected, (n, bound, result))

    def test_large_values_against_definitive_reference(self):
        rng = random.Random(190001)
        values = [2**61 - 1, 2**64 - 59, 341550071728321, 3825123056546413051,
                  1000000007**2, 4294967291 * 4294967279]
        values += [rng.randrange(2**63, 2**64) | 1 for _ in range(150)]
        for n in values:
            for bound in ("conservative", "rational"):
                result = miller_grh(n, bound=bound)
                self.assertEqual(result.classified_as_prime, bool(isprime(n)), (n, bound))

    def test_fast_screen_can_accept_composite(self):
        n = 341550071728321
        self.assertFalse(isprime(n))
        self.assertEqual(fixed_base_screen(n).verdict, "probable_prime")
        result = miller_grh(n)
        self.assertEqual(result.verdict, "composite")
        self.assertIsNotNone(result.witness)

    def test_budget_boundary_never_promotes_partial_test(self):
        n = 1009
        required = grh_base_limit(n) - 1
        partial = miller_grh(n, max_bases=required - 1)
        complete = miller_grh(n, max_bases=required)
        self.assertEqual(partial.verdict, "inconclusive")
        self.assertIsNone(partial.classified_as_prime)
        self.assertEqual(complete.verdict, "prime_under_grh")
        self.assertEqual(miller_grh(n, max_bases=0).bases_tested, 0)

    def test_integer_bounds_cover_published_real_bound(self):
        with localcontext() as context:
            context.prec = 100
            for bits in range(6, 257):
                for n in (2**(bits - 1), 2**bits - 1):
                    target = 2 * Decimal(n).ln() ** 2
                    for bound in ("conservative", "rational"):
                        self.assertGreaterEqual(Decimal(grh_base_limit(n, bound)), target)

    def test_factor_evidence_is_checkable(self):
        for n in (49, 1681, 1000000007**2, 97 * 31):
            result = miller_grh(n)
            self.assertEqual(result.verdict, "composite")
            self.assertIsNotNone(result.factor)
            self.assertEqual(n % result.factor, 0)
            self.assertTrue(1 < result.factor < n)

    def test_inputs_and_empty_screen(self):
        for value in (1.0, True, "41"):
            with self.assertRaises(TypeError):
                miller_grh(value)
        with self.assertRaises(ValueError):
            fixed_base_screen(41, ())
        with self.assertRaises(ValueError):
            miller_grh(41, max_bases=-1)
        with self.assertRaises(ValueError):
            miller_grh(41, bound="unverified")


if __name__ == "__main__":
    unittest.main()
