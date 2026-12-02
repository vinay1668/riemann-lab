# Research notebook

## What we are trying to achieve

Build software whose value follows from both mathematical reasoning and measured
behavior. A useful outcome might be a faster routine, a guaranteed search limit,
or a reliable way to decide that a promising-looking approach is not worthwhile.

You do not need to be a number theorist to participate. Your software engineering
skills apply directly: understand a specification, implement it, challenge it with
tests, measure it, and examine the gap between the model and the real system.

## Shortlist of computational consequences

| Candidate | Software application | First research question | Status |
| --- | --- | --- | --- |
| Miller/Bach witness bound | Guaranteed primality testing | Does checking a bounded sequence beat established methods? | Implemented; see Experiment 001 |
| Least quadratic non-residue bound | A building block for modular square roots | Is the guarantee useful in practice, and does tighter search change actual work? | Next candidate; primary corollary identified |
| First prime in an arithmetic progression | Find primes with specified remainders | How expensive is a guaranteed search compared with observed search distances? | Later; primary corollary identified |

The shortlist is a feasibility map. None of these is a claim of a new algorithm.

## Experiment 001: primality

**Question:** does the GRH-dependent stopping guarantee yield a competitive
primality implementation on 16–64-bit inputs?

We built a readable baseline and a tighter integer bound, then compared them
with a quick screen and SymPy. The important observation to watch for is that a
mathematical guarantee may improve confidence without improving practical speed.
Prime inputs force a complete search; many composites are rejected immediately.
Those workloads must be reported separately.

The tighter bound was chosen by mathematical reasoning before timing either
dataset. Exploratory and held-out numbers use separate deterministic seeds.
Inputs, raw timing repetitions, source hashes, and generated reports are saved.
The held-out numbers become public once saved; future tuning needs a new set.

Read the [measured report](../results/experiment-001/REPORT.md) for the actual outcome.

### First measured finding — 28 November 2026

The saved run contains 261 inputs and seven repetitions per algorithm/input.
The rational bound reduced the number of rounds on prime inputs by **51.8%**
and improved runtime by about **2.1x** over our conservative baseline. On held-out
prime inputs it was still about **400x slower than SymPy**. These are results on
this machine and dataset, not a claim about every implementation or integer size.

Both GRH variants agreed with the reference on every input. The quick seven-base
screen accepted two known composites as probable primes, demonstrating why its
result label matters. Nine software tests passed, including an independent sieve
comparison through 10,000 and larger-number checks in SymPy's definitive range.

**Decision:** preserve the working implementation and evidence. Do not spend time
porting this primality experiment to a faster language yet. Investigate another
consequence with a closer connection to useful computations.

## How we decide what to do next

1. Check the source's exact statement, range, and assumptions.
2. Establish a reference implementation and independently checkable examples.
3. Change one idea at a time and measure comparable workloads.
4. Retain a result only with its evidence, including negative findings.
5. Decide whether further work is justified or another consequence looks better.

The source theorem, its mathematical consequence, the code, and the benchmark are
four different things. Formal checking of one does not automatically certify the
others. We keep the labels explicit rather than letting that distinction disappear.

## Next milestone

The Lean source is now available in the separate sibling folder `riemann-proof`,
pinned to the revision cited by MIT's verification report. We inspected its
statement and theorem entry points locally, but have not compiled or verified
it here. See [the local proof reference](PROOF_REFERENCE.md) for paths, scope,
and the proposed modular-square-root milestone.

Directly inspect Bach's original statement when an accessible copy is available.
Then investigate a bounded quadratic non-residue finder and its connection to
modular square roots. Start with small prime moduli and exhaustive verification;
compare its measured work against an ordinary sequential search before claiming
that a tighter worst-case bound makes average execution faster.

This notebook and the saved runs preserve project state. The current program runs
bounded experiments locally. It has no background AI worker and makes no paid
API calls. We can pursue the next milestone together or set an explicit Codex
Goal for a longer autonomous research phase.

## Experiment 002 finished

[The square-root report](../results/experiment-002/REPORT.md) traces the relevant Lean declarations, records the 12-field benchmark and gives an exhaustive 16-bit witness bound. A batch of 64 values justified reusing setup on this machine. The artifact is ready for another researcher to reproduce. A future comparison with a specialized finite-field library would address the remaining performance question.

## Experiment 003 and prior art

The [engineering field notes](ENGINEERING_FIELD_NOTES.md) document historical precedents for experiment 002 and trace the greedy spanning lemma through the Lean source. On the fixed-width CRC example, 17 synthetic fixtures span the entire two-byte domain, and a deliberately nonlinear change passed those 17 cases while failing once exhaustively. Real CI savings remain unmeasured.

## 29 November 2026 · Budgeting from an intermediate step

The two few-translates lemmas have different names and trade off count against rank coverage. Keeping the integer gain from their spread premise gives an executable finite-dimensional budget. At dimensions 10 and 100 and spread error 3/100, 38 selections suffice for a rank floor of 88. This is a conditional calculation. A practical follow-up would need a family of maps with independently justified spread and a way to choose the maps. The [worked comparison](SPAN_BUDGET.md) includes both source formulas, a reproducible example and the prior-art check.

## 29 November 2026 · Public release

Prepared the complete lab for publication with a detailed README, an MIT license, portable documentation paths and source links, and an initial privacy and credential audit. Retained original benchmark artifacts and their historical hashes. All 21 tests passed before publication. The audit record is in [PUBLICATION_AUDIT.md](PUBLICATION_AUDIT.md).

## 2 December 2026 · Common-denominator storage

Implemented lcm-size using the reported end-to-end Schoenfeld theorem. Compared against exact math.lcm for every positive N through 2,000 and exercised all three capacity verdicts. The theoretical contribution available to the tool is an all-range error guarantee. Practical demand and first implementation status remain open.

## 2 December 2026 · Resource-bound automation investigation

Inspected the logarithmic bound machinery in the pinned Lean source, especially `HasLogUpper`, `HasLogLower`, arithmetic instances and `le_of_hasLogBound` in `grh/src/New/Reduction/Data/Magnitudes.lean`. These rules propagate bounds through products, powers, square roots and other expressions before comparing exponents. The compact edition contains 142 source lines referencing `D.le_of_hasLogBound` across 40 files. This is a source-text count at the existing pinned revision.

A possible application is a developer tool for checking memory-saving claims against explicit input contracts. Worked through a model where the original allocation is `8*n*n` bytes and the revised allocation is `16*n*b + 8*n` bytes. Under `n >= 65536`, `b >= 1` and `b*b <= n`, we have `b <= sqrt(n) <= n/256`. Consequently the revised/original ratio is at most `2/256 + 1/65536 = 513/65536`, approximately 0.7828%. If `b = n`, that ratio exceeds two, illustrating why the contract matters.

This derivation was checked with exact rational arithmetic and several boundary examples. It has no Lean verification in this lab. An application would need a separate justification that its allocation formulas describe the actual code and account for the memory being claimed.

The resource-contract checker remains a proposal. The latest investigation added source analysis and a worked mathematical example. General resource-bound inference and certified resource analysis already exist. We have established neither worldwide novelty nor a practical capability that depends on the final RH theorem. Earlier descriptions overstated how closely these candidates matched the requested novelty criterion.

Primary comparisons include [Resource Aware ML](https://www.raml.co/about/) and [Compositional Certified Resource Bounds](https://www.cs.yale.edu/homes/qcar/aaa/). The [pinned source component](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Data/Magnitudes.lean#L165) supplies the specific machinery considered for reuse. This investigation also inspected the near-isometry and second-moment spreading argument in FewTranslates.lean. Related sensor-selection methods already exist, including [FrameSense](https://arxiv.org/abs/1305.6292).
