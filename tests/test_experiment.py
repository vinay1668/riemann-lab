import contextlib
import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from riemann_lab.experiment import make_cases, run


class ExperimentTests(unittest.TestCase):
    def test_reproducible_disjoint_datasets_with_definitive_labels(self):
        cases = make_cases(2, 123)
        self.assertEqual(cases, make_cases(2, 123))
        self.assertNotEqual(cases, make_cases(2, 124))
        self.assertEqual(len({c.n for c in cases}), len(cases))
        self.assertTrue(all(c.n < 2**64 for c in cases))
        self.assertEqual({c.split for c in cases}, {"exploratory", "heldout"})
        self.assertTrue(all(not c.expected_prime for c in cases if c.category in {"pseudoprime", "semiprime"}))

    def test_real_experiment_writes_auditable_artifacts_and_refuses_overwrite(self):
        with TemporaryDirectory() as temporary, contextlib.redirect_stdout(io.StringIO()):
            output = Path(temporary) / "run"
            run(samples=1, repeats=1, seed=7, output=output)
            metadata = json.loads((output / "metadata.json").read_text())
            cases = json.loads((output / "cases.json").read_text())
            with (output / "measurements.csv").open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(metadata["status"], "complete")
            self.assertEqual(len(rows), 4 * len(cases))
            self.assertTrue(all(len(json.loads(r["raw_ns"])) == 1 for r in rows))
            self.assertTrue(all(r["classification_mismatch"] == "False" for r in rows if r["algorithm"] != "fixed_base_screen"))
            report = (output / "REPORT.md").read_text()
            self.assertIn("not been formally verified", report)
            self.assertIn("341550071728321", report)
            with self.assertRaises(FileExistsError):
                run(samples=1, repeats=1, seed=7, output=output)


if __name__ == "__main__":
    unittest.main()
