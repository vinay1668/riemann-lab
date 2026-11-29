import unittest
from riemann_lab.affine_fixtures import select_fixtures


class AffineTests(unittest.TestCase):
    def test_offset_and_deficient_span(self):
        points = [bytes([x]) for x in (7, 4, 5, 6, 5)]
        # These four points live in a 2-dimensional affine plane.
        self.assertEqual(select_fixtures(points, 1), points[:3])

    def test_full_basis_and_lengths(self):
        points = [bytes([0])] + [bytes([1 << i]) for i in range(8)]
        self.assertEqual(select_fixtures(points + [b'\xff'], 1), points)
        with self.assertRaises(ValueError):
            select_fixtures(points + [b''], 1)
