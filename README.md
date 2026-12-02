# Riemann Lab

A small Python research workshop exploring how mathematical guarantees and intermediate steps in a Lean proof can inform useful software.

This repository contains the complete lab work so far, including working algorithms, tests, frozen experiment inputs, raw measurements, reports, and research notes. It began with a software engineer's question about extracting practical tools from research on the Riemann hypothesis. The resulting experiments investigate primality, modular square roots, checksum test selection, and rank coverage planning.

The work has produced several usable prototypes and measured findings. Worldwide novelty remains unestablished. Each experiment records the mathematical assumptions and the evidence behind its result so another developer can reproduce it, challenge it, or extend it.

## Start here

You need Python 3.11 or newer and Git. The pinned Python dependency is SymPy 1.14.0.

```bash
git clone https://github.com/vinay1668/riemann-lab.git
cd riemann-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m riemann_lab --help
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell. The commands below assume you are in the repository root with that environment active.

To open the project in VS Code, run `code .`. The `.vscode` folder includes tasks for tests and the primality experiment, plus optional Python debugger configurations.

All experiments execute locally. Their runtime consists of Python computations. No API key, model subscription, or paid model calls are required. The test suite currently contains 23 tests. The integration test for proof comparison runs when the sibling Lean checkout is present and otherwise reports a skip.

## What we investigated and found

| Work | Practical question | Result and scope |
| --- | --- | --- |
| Experiment 001 | Can a GRH witness bound improve primality testing? | A tighter integer bound roughly halved our baseline's work, but the implementation remained about 400 times slower than SymPy on held-out prime inputs. |
| Experiment 002 | Can repeated modular square roots share expensive setup? | One prepared field per 64-input batch took about 4.33 ms in aggregate across 12 fields, compared with 23.17 ms for the tested SymPy calls. |
| Experiment 003 | Can we reduce fixed-length checksum test fixtures while preserving affine coverage? | 17 selected two-byte fixtures spanned all 65,536 possible inputs. A deliberately nonlinear exception demonstrated the limit of the guarantee. |
| Rank budget | How much independent coverage follows from a budget of linear maps? | An exact integer recurrence derived from a spread assumption guarantees 88 of 100 directions within 38 selections for the worked input. |
| Proof comparison | Where does the same argument appear in the two Lean editions? | Three manually reviewed declaration pairs can be inspected with their source statements, line numbers, and local import footprints. |

Timing figures describe one machine and the saved workloads. Read the reports before extrapolating to another application.

## Why Python?

Python supplies exact integers, rational arithmetic, modular exponentiation, and a mature comparison library in SymPy. These make mathematical specifications readable and experiments inexpensive to revise. A faster language would become justified by a measured bottleneck and a useful target workload.

## Experiment 001 — primality with an explicit work limit

A Miller–Rabin round can demonstrate that an integer is composite. Under the relevant published GRH argument, testing a sufficiently long bounded sequence also provides a deterministic primality guarantee. The program implements two conservative integer translations of the witness bound, alongside a seven-base screen and a SymPy reference.

```bash
python -m riemann_lab check 341550071728321
python -m riemann_lab check 1009 --max-bases 5
python -m riemann_lab experiment --samples 8 --repeats 7 --seed 20261128 --output results/my-primality-run
```

The first number is a known composite accepted by the quick screen. The second command intentionally supplies too little work for the GRH method and returns an inconclusive result. The JSON distinguishes composite evidence, a passed screen, primality under the inherited assumption, and a work limit.

We froze exploratory and held-out inputs, randomized algorithm order during measurement, warmed the methods, and saved every repetition. The original run contains 261 inputs with seven repetitions. A rational upper bound reduced bases tested on prime inputs by 51.8%, giving about a 2.1-fold improvement over our conservative baseline. SymPy remained far faster on those inputs. The seven-base screen accepted two known composites, illustrating why its result label matters.

The public held-out dataset has now been used and published. Further tuning should use newly frozen inputs for fresh validation. Output directories with saved data are protected against silent overwrite.

Read the [full report](results/experiment-001/REPORT.md), [mathematical derivation](docs/MATHEMATICS.md), and [raw measurements](results/experiment-001/measurements.csv).

## Experiment 002 — reusable modular square roots

For a prime modulus, find a number whose square has a requested remainder. Some remainders have no root. A reusable `PrimeField` validates the modulus and caches the setup for Tonelli–Shanks when needed.

```python
from riemann_lab.square_roots import PrimeField

field = PrimeField(13)
print(field.sqrt_many([10, 2, 0]))  # [6, None, 0]
print(field.sqrt(10))              # 6, since 6*6 % 13 == 10
```

```bash
python -m riemann_lab sqrt 13 10 2 0
python -m benchmarks.square_roots results/my-sqrt-run
```

The implementation supports prime integers below `2**64`, returns the smaller root, and validates calculated roots by squaring. Non-residues produce `None`. Invalid moduli raise an error. The non-residue search has an explicit cap derived through a published GRH corollary and fails explicitly if that cap produces no witness.

The benchmark uses 12 frozen prime fields across three bit sizes and four values of the exponent of two in `p−1`. Each field has 64 inputs. It separates setup, warm batches, cold batches, repeated fresh construction, and the SymPy baseline. Every output matched the reference. An exhaustive census over primes congruent to one modulo four below 65,536 found a largest least positive non-residue of 23, attained at 53,881. That census supports a finite-range claim.

Caching modulus-specific setup is an established technique. These variable-time Python routines suit experimentation. Cryptographic use involving secrets requires an implementation vetted for the relevant protocol.

Read the [report](results/experiment-002/REPORT.md), [measurements](results/experiment-002/measurements.json), and [frozen corpus](benchmarks/sqrt_inputs.json). The input generator uses exclusive creation, so invoking it against the existing corpus raises an error. Preserve the published corpus when making a fresh dataset.

## Experiment 003 — selecting checksum fixtures

A fixed-length CRC is an affine function over binary vectors. Two affine functions that agree on a spanning affine basis agree on the full domain. Gaussian elimination over XOR operations lets us retain a small subset of fixtures that carries the original corpus's affine span.

```python
from riemann_lab.affine_fixtures import select_fixtures

fixtures = [b'\x00\x00', b'\x00\x01', b'\x00\x02', b'\x00\x03']
selected = select_fixtures(fixtures, width_bytes=2)
print([item.hex() for item in selected])
```

```bash
python -m benchmarks.affine_crc
```

The experiment starts with 256 deterministic two-byte fixtures and selects 17 that span the entire two-byte domain. It independently enumerates their XOR span, checks a bitwise CRC implementation against `zlib.crc32` on all 65,536 inputs, and tests two deliberate mutations. An exceptional change at one unselected input passes the selected fixtures and fails exhaustive testing. Affine behavior is therefore a necessary premise for the guarantee.

The Lean proof's few-translates argument inspired the question about reducing coverage sets. The implementation uses its own elementary binary affine-span argument. Actual CI cost savings remain unmeasured.

Read the [engineering notes](docs/ENGINEERING_FIELD_NOTES.md) and [saved experiment record](results/experiment-003/record.json).

## Estimate the size of a common multiple before allocating it

An exact arithmetic program may need a shared denominator divisible by every integer through N. The smallest such denominator is their least common multiple. To decide whether its packed unsigned representation fits in 181 GB, run:

```bash
python -m riemann_lab lcm-size 1000000000000 --bytes 181000000000
```

The interval is 180,331,143,345 through 180,342,616,878 bytes, so the answer is `fits`. If the capacity falls inside the interval below its upper endpoint, the answer is `undetermined`. These are serialized payload bytes. An arithmetic library's peak working memory requires a separate estimate.

Each prime contributes one factor to the LCM for every power of that prime at most N. Taking natural logarithms gives exactly the Chebyshev function ψ(N). Schoenfeld's theorem bounds its distance from N for all real x ≥ 73.2. Divide by ln(2), round down and add one to obtain the bit length. The implementation encloses correctly rounded logarithms between adjacent decimals, uses exact rational arithmetic afterward, rounds the square root upward, and uses 3 as a lower bound for π. These choices widen the interval conservatively. Below N = 74 the command computes the LCM exactly.

The published Lean check connects RH to the *all-input* Schoenfeld estimate, and proves the converse for the original estimate. Earlier work covered finite ranges. An individual LCM could always be computed by other means. This Python implementation has been tested against exact LCMs and has no local Lean verification. [End-to-end Lean verification](https://math.mit.edu/~drew/shortgrh/) · [Earlier finite-range results](https://arxiv.org/abs/1410.7015)

## Rank budget — a finite calculation from an intermediate proof step

Suppose a calibration system has 100 independent signal directions. Each available configuration maps ten inputs into that space. Some configurations may overlap heavily. The proof's `IsSpread` condition bounds how badly all available configurations can overlap with any already-covered subspace.

Under that condition, the rank identity in the proof gives a guaranteed next gain. We retain integer rounding at each step to calculate how much coverage is achievable with a finite budget.

```bash
python -m riemann_lab span-budget --source-dim 10 --target-dim 100 --spread 3/100 --maps 38
```

This produces a conditional existence guarantee of at least 88 independent directions within 38 selections. It accepts positive source and target dimensions with source dimension at most target dimension, a nonnegative rational spread error, and a nonnegative map budget.

The caller must justify the spread condition for the family of maps. The calculator does not select actual configurations. Real systems also introduce measurement noise and numerical rank issues outside this exact model. Its practical value is a planning bound when the mathematical premise can be established.

The [worked derivation](docs/SPAN_BUDGET.md) explains the premise, the recurrence, a family that satisfies it, and comparisons with the two editions' final closed-form estimates. Tests independently enumerate allowable integer preimage dimensions on small inputs to check the calculation.

## Inspecting the Lean source

The separate upstream repository contains readable and compact editions of a Lean proof for RH and GRH for Dirichlet L-functions. This lab studied a pinned snapshot and reported external verification evidence. Lean and Lake builds were not performed as part of this lab. The Python implementations and literature-to-code connections have no end-to-end Lean certification here.

The source is optional for all commands except `proof-compare` and its integration test. Clone it next to this repository, using GitHub CLI if available.

```bash
cd ..
gh repo clone lsernau/grh-lean riemann-proof
git -C riemann-proof checkout --detach 72fead102f663d5c7a407964a13dc0cf9d977207
cd riemann-lab
python -m riemann_lab proof-compare few-translates
python -m riemann_lab proof-compare main-inequality
python -m riemann_lab proof-compare one-sided
```

Use `--proof /path/to/riemann-proof` for another location. Add `--modules` to list transitive local imports. Either declaration's short source name can also identify its reviewed pair.

The pairings are manually reviewed for the pinned revision. The command reads source text using the simple import and declaration syntax in that snapshot. It displays declaration headers, which may rely on surrounding section variables. Import counts cover whole local files and stop at Mathlib. They help assess how much source a direct import brings in. Formal semantic equivalence between paired statements requires further work.

The proof source remains in its upstream repository under its own license. The [proof reference](docs/PROOF_REFERENCE.md) and [source register](docs/SOURCES.md) record scope, assumptions and the historical verification snapshot. Follow the upstream instructions if you want to build Lean independently.

## How the work was carried out

1. Identify a precise mathematical statement and its domain and assumptions.
2. Trace the relevant declarations in the pinned Lean source and consult the computational literature.
3. Implement a bounded Python prototype with explicit results for failures or exhausted budgets.
4. Compare against independent checks, exhaustive small domains, or established software.
5. Freeze experiment inputs and save raw repetitions, runtime versions, seeds and hashes.
6. Document the outcome, including slower methods and limitations, before choosing the next question.

Development was interactive with an AI coding assistant. The programs themselves make no model calls. The repository contains reproducible experiment runners and research records. The current work has no background autonomous research controller.

## Repository map

| Path | Contents |
| --- | --- |
| `riemann_lab/primality.py` | Miller variants, screen, guarantees and work limits |
| `riemann_lab/square_roots.py` | Reusable prime-field square roots |
| `riemann_lab/affine_fixtures.py` | Affine fixture selection by XOR elimination |
| `riemann_lab/span_budget.py` | Rational integer-rank budget calculation |
| `riemann_lab/proof_compare.py` | Reviewed Lean declaration pairs and import traversal |
| `riemann_lab/experiment.py` | Primality datasets, timing, hashes and report generation |
| `riemann_lab/__main__.py` | Command-line entry points |
| `benchmarks/` | Square-root and CRC runners and frozen square-root inputs |
| `tests/` | Algorithm, boundary and experiment integration checks |
| `results/experiment-001/` | Primality cases, measurements, metadata and report |
| `results/experiment-002/` | Square-root measurements, census and report |
| `results/experiment-003/` | Affine fixture and mutation experiment record |
| `docs/NOTEBOOK.md` | Chronological investigation notes and decisions |
| `docs/ENGINEERING_FIELD_NOTES.md` | Plain-language account and prior art |
| `docs/SPAN_BUDGET.md` | Rank-budget derivation and worked examples |
| `docs/SOURCES.md` | Primary sources and exact scope |
| `docs/PUBLICATION_AUDIT.md` | Publication audit and privacy decisions |
| `AGENTS.md` | Instructions for coding assistants working on this lab |

## Reproducing and extending the work

Run the test suite before changing algorithms. Preserve published inputs and saved result folders. Generate each new run in an unused output directory. For CRC output, the command prints JSON to the terminal. To save it safely to a new file on Bash, enable `set -o noclobber` before redirecting output.

The saved source hashes identify the versions used for each measurement. Source files have evolved since those runs, so current hashes can differ. Environment metadata includes the OS, Python and dependency versions and CPU architecture. Benchmark timing has ordinary desktop-process variability, and cross-machine comparisons need new measurements.

A contribution should identify a specific question, show its mathematical premises, provide a runnable change, and record the evidence needed to evaluate it. Useful targets include an independently justified real family of measurement maps, comparison with a specialized finite-field library, and formal verification of the rank recurrence. Existing inputs can support regression checks, while new performance claims need appropriately fresh workloads.

Fork the repository, create a branch, make a focused change, run `python -m unittest discover -s tests -v`, and open a pull request explaining the behavior and evidence. Include negative results when they explain a research decision.

## License

The lab's code and documentation are available under the MIT license in [LICENSE](LICENSE). Referenced papers, dependencies and the separately cloned Lean source retain their respective licenses.
