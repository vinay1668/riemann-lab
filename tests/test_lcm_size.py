import unittest
from math import lcm

from riemann_lab.lcm_size import bit_bounds, size_report


class LcmSizeTests(unittest.TestCase):
    def test_encloses_exact_lcms(self):
        actual = 1
        for n in range(1, 2001):
            actual = lcm(actual, n)
            lo, hi = bit_bounds(n)
            self.assertLessEqual(lo, actual.bit_length())
            self.assertGreaterEqual(hi, actual.bit_length())
            if n < 74:
                self.assertEqual(lo, hi)

    def test_capacity_boundaries(self):
        n = 10**100
        report = size_report(n)
        lo, hi = report["min_bytes"], report["max_bytes"]
        self.assertLess(lo, hi)
        for cap, verdict in [(lo - 1, "too_large"), (lo, "undetermined"),
                             (hi - 1, "undetermined"), (hi, "fits")]:
            self.assertEqual(size_report(n, cap)["verdict"], verdict)
