"""A bounded, repeatable experiment. No network access or model calls."""

from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
import csv
import json
from pathlib import Path
import platform
import random
from statistics import median
import sys
from time import perf_counter_ns
from uuid import uuid4

import sympy

from . import __version__
from .primality import Result, fixed_base_screen, miller_grh


ROOT = Path(__file__).resolve().parents[1]
BIT_SIZES = (16, 24, 32, 48, 64)


@dataclass(frozen=True)
class Case:
    id: str
    split: str
    category: str
    n: int
    expected_prime: bool


def make_cases(samples: int, seed: int) -> list[Case]:
    """Freeze separate exploratory and held-out inputs before any timing.

SymPy supplies labels and prime generation; this is not an independently
implemented oracle. Tests additionally compare against an independent sieve.
All benchmark integers are strictly below 2**64, SymPy's definitive range.
"""
    if not 1 <= samples <= 100:
        raise ValueError("samples must be between 1 and 100")
    cases: list[Case] = []
    seen: set[int] = set()

    def add(n: int, split: str, category: str) -> bool:
        if n in seen:
            return False
        if n >= 2**64:
            raise ValueError("Benchmark inputs must be below 2**64")
        seen.add(n)
        cases.append(Case(f"{split}-{len(cases):04d}", split, category, n, bool(sympy.isprime(n))))
        return True

    for n in (-7, -1, 0, 1, 2, 3, 4, 37, 41, 49, 97, 121, 1681):
        add(n, "exploratory", "edge")
    # Deliberately difficult composites; some fool the seven-base screen.
    for n in (2047, 1373653, 25326001, 3215031751, 2152302898747, 3474749660383):
        add(n, "exploratory", "pseudoprime")
    for n in (341550071728321, 3825123056546413051):
        add(n, "heldout", "pseudoprime")
    for split, salt in (("exploratory", 0), ("heldout", 0x5EEDBEEF)):
        rng = random.Random(seed ^ salt)
        for bits in BIT_SIZES:
            for category in ("prime", "semiprime", "random_odd"):
                count = 0
                while count < samples:
                    if category == "prime":
                        n = int(sympy.nextprime(rng.randrange(1 << (bits - 1), (1 << bits) - 256)))
                    elif category == "semiprime":
                        half = bits // 2
                        p = int(sympy.nextprime(rng.randrange(1 << (half - 1), (1 << half) - 16)))
                        q = int(sympy.nextprime(rng.randrange(1 << (bits - half - 1), (1 << (bits - half)) - 16)))
                        n = p * q
                    else:
                        n = rng.randrange(1 << (bits - 1), 1 << bits) | 1
                    count += add(n, split, category)
    return cases


def _reference(n: int) -> Result:
    return Result(n, "sympy_isprime", "prime" if sympy.isprime(n) else ("not_prime" if n < 2 else "composite"))


ALGORITHMS = {
    "miller_grh_conservative": lambda n: miller_grh(n, bound="conservative"),
    "miller_grh_rational": lambda n: miller_grh(n, bound="rational"),
    "fixed_base_screen": fixed_base_screen,
    "sympy_isprime": _reference,
}


def _write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _fingerprints() -> dict[str, str]:
    paths = sorted((ROOT / "riemann_lab").glob("*.py"))
    paths += [ROOT / "requirements.txt", ROOT / "docs" / "MATHEMATICS.md"]
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}


def aggregate(rows: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for row in rows:
        for group in ("all", "prime_inputs" if row["expected_prime"] else "nonprime_inputs"):
            groups[(row["split"], group, row["algorithm"])].append(row)
    return [{
        "split": split,
        "group": group,
        "algorithm": algorithm,
        "cases": len(items),
        "sum_case_medians_ns": sum(item["median_ns"] for item in items),
        "median_case_ns": median(item["median_ns"] for item in items),
        "total_bases": sum(item["bases_tested"] for item in items),
        "classification_mismatches": sum(item["classification_mismatch"] for item in items),
        "inconclusive": sum(item["verdict"] == "inconclusive" for item in items),
    } for (split, group, algorithm), items in sorted(groups.items())]


def render_report(metadata: dict, summary: list[dict], rows: list[dict]) -> str:
    lookup = {(r["split"], r["group"], r["algorithm"]): r for r in summary}
    lines = [
        "# Experiment 001: does a GRH guarantee make primality testing competitive?", "",
        f"Run: `{metadata['run_id']}`. Python {platform.python_version()}, SymPy {sympy.__version__}.", "",
        "## What we did", "",
        "We tested two implementations of Miller's GRH-based stopping rule, a seven-base screen, "
        "and SymPy's established primality function. The rational bound is a tighter implementation "
        "of the same published guarantee; it is not a new number-theory theorem.", "",
        f"Dataset: {metadata['case_count']} fixed inputs, 16–64-bit generated cases plus edge cases and "
        f"pseudoprimes; {metadata['repeats']} measured repetitions per algorithm/input after warmup.", "",
        "## Measured results", "",
        "These are sums of per-input median runtimes, not the wall time of the whole experiment. "
        "Read the prime and nonprime groups separately: composites often exit early.", "",
        "| Split | Inputs | Algorithm | Cases | Total median time (ms) | Bases tested | Mismatches |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for item in summary:
        if item["group"] == "all":
            continue
        lines.append(f"| {item['split']} | {item['group']} | {item['algorithm']} | {item['cases']} "
                     f"| {item['sum_case_medians_ns'] / 1e6:.3f} | {item['total_bases']} "
                     f"| {item['classification_mismatches']} |")
    lines += ["", "## What the evidence says", ""]
    for split in ("exploratory", "heldout"):
        coarse = lookup[(split, "prime_inputs", "miller_grh_conservative")]
        tight = lookup[(split, "prime_inputs", "miller_grh_rational")]
        reference = lookup[(split, "prime_inputs", "sympy_isprime")]
        time_ratio = coarse["sum_case_medians_ns"] / tight["sum_case_medians_ns"]
        vs_reference = tight["sum_case_medians_ns"] / reference["sum_case_medians_ns"]
        saved = 100 * (1 - tight["total_bases"] / coarse["total_bases"])
        lines.append(f"- {split}: the rational bound used {saved:.1f}% fewer primality-test bases on "
                     f"prime inputs. Conservative/rational runtime ratio: {time_ratio:.2f}×; "
                     f"rational/SymPy runtime ratio: {vs_reference:.2f}×. A ratio above 1 means the numerator is slower.")
    strict = [r for r in rows if r["algorithm"] != "fixed_base_screen"]
    lines.append(f"- GRH implementations and SymPy: {sum(r['classification_mismatch'] for r in strict)} "
                 f"classification disagreements and {sum(r['verdict'] == 'inconclusive' for r in strict)} inconclusive results.")
    false_positives = [r for r in rows if r["algorithm"] == "fixed_base_screen" and r["classification_mismatch"]]
    lines.append(f"- The fixed-base screen accepted {len(false_positives)} tested composites as probable primes. "
                 "That is why its success verdict is deliberately weaker.")
    for row in false_positives:
        lines.append(f"  - `{row['n']}` ({row['split']}, {row['category']}).")
    heldout = lookup[("heldout", "prime_inputs", "miller_grh_rational")]
    ref = lookup[("heldout", "prime_inputs", "sympy_isprime")]
    if heldout["sum_case_medians_ns"] > ref["sum_case_medians_ns"]:
        lines += ["", "**Decision:** the tighter bound improves our baseline, but this run does not justify "
                  "replacing SymPy for primality testing. Investigate another computational consequence "
                  "before investing in a faster implementation language."]
    else:
        lines += ["", "**Decision:** the candidate merits another independent benchmark; this small run "
                  "is insufficient to claim a general performance advantage."]
    lines += [
        "", "## Limits and trust boundary", "",
        "- All inputs are below 2**64, where SymPy documents definitive answers. Larger-number performance is unmeasured.",
        "- Labels and generated primes use SymPy. The unit tests also use an independent sieve for small integers.",
        "- Both GRH variants share a round implementation. Agreement between them alone is not independent validation.",
        "- The screen has weaker guarantees. Its speed is not a like-for-like substitute for a proof.",
        "- Algorithm order is shuffled per repetition; timings include Python calls/result construction, "
        "exclude input generation/imports, and have no CPU isolation. Small timings are noisy.",
        "- Held-out inputs were frozen before timings and were not used to choose the rational bound. "
        "They are visible for reproducibility and will need replacement for future tuning.",
        "- Published proof-verification reports are sources, not checks run by this repository. "
        "The chain from the reported GRH theorem through the literature to this Python implementation "
        "has not been formally verified. `prime_under_grh` preserves that assumption boundary.",
        "- No new theorem or globally fastest algorithm is claimed.",
        "", "## Next experiment", "",
        "Study bounded searches for quadratic non-residues (Lamzouri–Li–Soundararajan, Corollary 1.1), "
        "then examine their role in modular square roots. Confirm the exact assumptions, compare existing "
        "methods, and keep mathematical guarantees separate from observed average performance.",
        "", "## Reproduce and inspect", "", "From the project folder:", "", "```bash",
        f"python3 -m riemann_lab experiment --seed {metadata['seed']} --samples {metadata['samples']} --repeats {metadata['repeats']}",
        "python3 -m unittest discover -s tests -v", "```", "",
        "`cases.json` freezes inputs; `measurements.csv` contains each input/algorithm and all raw timings; "
        "`summary.json` contains aggregates; `metadata.json` records parameters, source hashes, and environment. "
        "Source references and the proof-status snapshot are in `../../docs/SOURCES.md`.", "",
    ]
    return "\n".join(lines)


def run(*, samples: int = 3, repeats: int = 3, seed: int = 20261128, output: Path | None = None) -> Path:
    if not 1 <= repeats <= 100:
        raise ValueError("repeats must be between 1 and 100")
    cases = make_cases(samples, seed)
    now = datetime.now(timezone.utc)
    run_id = now.strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    output = output.resolve() if output is not None else ROOT / "results" / run_id
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise FileExistsError(f"Refusing to overwrite existing results: {output}")
    output.mkdir(parents=True, exist_ok=True)
    serialized_cases = [{**asdict(case), "n": str(case.n)} for case in cases]
    metadata = {
        "run_id": run_id, "status": "running", "started_at_utc": now.isoformat(),
        "seed": seed, "samples": samples, "repeats": repeats, "case_count": len(cases),
        "python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
        "sympy_version": sympy.__version__, "project_version": __version__,
        "source_sha256": _fingerprints(),
        "dataset_sha256": sha256(json.dumps(serialized_cases, sort_keys=True).encode()).hexdigest(),
        "oracle_scope": "All benchmark integers < 2**64; SymPy definitive in this range",
        "timing": "perf_counter_ns; warmup; shuffled algorithm order per repetition; no GC/CPU isolation",
    }
    _write_json(output / "cases.json", serialized_cases)
    _write_json(output / "metadata.json", metadata)
    rows: list[dict] = []
    rng = random.Random(seed ^ 0xA190)
    ordered = list(cases)
    rng.shuffle(ordered)
    for function in ALGORITHMS.values():
        function(1009)
    fields = ["case_id", "split", "category", "n", "bits", "expected_prime", "algorithm", "verdict",
              "bases_tested", "base_limit", "witness", "factor", "assumption", "median_ns", "raw_ns", "classification_mismatch"]
    try:
        with (output / "measurements.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            for index, case in enumerate(ordered, 1):
                measurements = defaultdict(list)
                outcomes = {}
                for _ in range(repeats):
                    names = list(ALGORITHMS)
                    rng.shuffle(names)
                    for name in names:
                        started = perf_counter_ns()
                        result = ALGORITHMS[name](case.n)
                        elapsed = perf_counter_ns() - started
                        measurements[name].append(elapsed)
                        outcomes[name] = result
                for name, result in outcomes.items():
                    mismatch = result.classified_as_prime is not None and result.classified_as_prime != case.expected_prime
                    row = {"case_id": case.id, "split": case.split, "category": case.category,
                           "n": str(case.n), "bits": case.n.bit_length(), "expected_prime": case.expected_prime,
                           **{k: v for k, v in asdict(result).items() if k != "n"},
                           "median_ns": median(measurements[name]), "raw_ns": json.dumps(measurements[name]),
                           "classification_mismatch": mismatch}
                    rows.append(row)
                    writer.writerow(row)
                    if mismatch and name != "fixed_base_screen":
                        raise RuntimeError(f"Correctness disagreement for {case.id}, {name}; run retained for diagnosis")
                handle.flush()
                if index == 1 or index % 20 == 0 or index == len(ordered):
                    print(f"Measured {index}/{len(ordered)} inputs", flush=True)
        summary = aggregate(rows)
        _write_json(output / "summary.json", summary)
        (output / "REPORT.md").write_text(render_report(metadata, summary, rows), encoding="utf-8")
        metadata["status"] = "complete"
        metadata["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        _write_json(output / "metadata.json", metadata)
    except BaseException as exc:
        metadata["status"] = "interrupted" if isinstance(exc, KeyboardInterrupt) else "failed"
        metadata["error"] = str(exc)
        _write_json(output / "metadata.json", metadata)
        raise
    return output
