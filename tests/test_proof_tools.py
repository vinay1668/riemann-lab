from fractions import Fraction
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from riemann_lab.proof_compare import DEFAULT_PROOF, PAIRS, compare, footprint, signature
from riemann_lab.span_budget import rank_floor


class TestBudget(unittest.TestCase):
    def test_stated_example(self):
        for maps, expected in [(0, 0), (1, 5), (21, 68), (37, 87), (38, 88), (44, 94), (1000, 94)]:
            self.assertEqual(rank_floor(10, 100, Fraction(3, 100), maps), expected)

    def test_against_one_step_preimage_inequality(self):
        # Independently find the largest allowable integer preimage dimension.
        for w in range(1, 11):
            for v in range(1, w + 1):
                for eta in (Fraction(0), Fraction(1, 100), Fraction(1, 4), Fraction(1, 2), Fraction(1)):
                    rank = 0
                    for steps in range(w + 2):
                        self.assertEqual(rank_floor(v, w, eta, steps), rank)
                        cap = v * ((1 + Fraction(rank, w)) / 2 + eta)
                        preimage = max(k for k in range(v + 1) if k <= cap)
                        rank += v - preimage

    def test_exact_threshold(self):
        for error, expected in [(0, 0), (-1, 1), (1, 0)]:
            eta = Fraction(1, 2) + Fraction(error, 10**80)
            self.assertEqual(rank_floor(1, 10, eta, 1), expected)
        self.assertEqual(rank_floor(1, 10**60, Fraction(1, 3), 10**60), ceil(Fraction(10**60, 3)))

    def test_invalid_domain(self):
        for args in [(0, 1, Fraction(0), 0), (4, 3, Fraction(0), 2),
                     (1, 3, Fraction(-1), 1), (1, 3, Fraction(0), -1)]:
            with self.assertRaises(ValueError):
                rank_floor(*args)


class TestProofComparison(unittest.TestCase):
    def test_diamond_and_external_boundary(self):
        with TemporaryDirectory() as folder:
            src = Path(folder)
            for filename, contents in {
                "A": "-- note\nimport B\nimport C\n", "B": "import D\n",
                "C": "import D\n", "D": "import Mathlib\n",
            }.items():
                (src / f"{filename}.lean").write_text(contents)
            self.assertEqual(footprint(src, "A"), (set("ABCD"), 6))

    def test_read_multiline_statement(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Lemma.lean"
            path.write_text("-- theorem x\ntheorem xG : True := trivial\nlemma x :\n    True := by trivial\n")
            self.assertEqual(signature(path, "x"), (3, "lemma x :\n    True"))
            with self.assertRaises(ValueError):
                signature(path, "missing")

    @unittest.skipUnless((DEFAULT_PROOF / "grh").is_dir(), "requires the sibling Lean checkout")
    def test_reviewed_pairs_resolve(self):
        for topic, pair in PAIRS.items():
            report = compare(DEFAULT_PROOF, pair.compact.name)
            self.assertEqual(report.splitlines()[0], topic)
            self.assertIn(pair.readable.name, report)
            self.assertEqual(report.count("Local import footprint"), 2)
