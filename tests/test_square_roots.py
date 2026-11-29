import unittest

from sympy import primerange, sqrt_mod

from riemann_lab.square_roots import PrimeField


class SquareRoots(unittest.TestCase):
    def test_every_residue_against_enumerated_squares(self):
        for p in primerange(2, 512):
            field = PrimeField(p)
            roots = {x*x % p: x for x in range(p // 2, -1, -1)}
            self.assertEqual(field.sqrt_many(range(p)), [roots.get(a) for a in range(p)], p)

    def test_large_moduli_and_reuse(self):
        for p in (65537, 998244353, 2**64 - 59, 2**61 - 1):
            field = PrimeField(p)
            values = [0, -1, -19, p + 9, 123456789**2, 7, -19]
            self.assertEqual(field.sqrt_many(iter(values)), [sqrt_mod(a, p) for a in values])

    def test_preconditions(self):
        for p in (True, 1, 0, -7, 9, 341550071728321, 2**64 + 13):
            with self.assertRaises(ValueError):
                PrimeField(p)
        with self.assertRaises(TypeError):
            PrimeField(13).sqrt(1.5)
