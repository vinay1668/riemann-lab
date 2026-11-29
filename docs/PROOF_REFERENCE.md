# Local Lean proof reference

Cloned using GitHub CLI on 2026-11-28 after network permission became available.

- Local folder: `../riemann-proof`
- Upstream: https://github.com/lsernau/grh-lean
- Pinned detached commit: `72fead102f663d5c7a407964a13dc0cf9d977207`
- Verification report for this revision: https://math.mit.edu/~drew/shortgrh/
- The checkout occupies about 54 MB before dependencies and compilation.

## What we inspected locally

`grh-compact/src/Statements.lean` defines the mathematical statements using
Mathlib. `grh-compact/src/Main.lean` exports five theorems, including
`riemannHypothesis` and three statements about Dirichlet L-functions. The
generalized statements cover Dirichlet characters; this does not establish
every generalization of the Riemann hypothesis for arbitrary L-functions.

The readable edition has a guide at `grh/GUIDE.md`. Both editions pin Lean
`v4.35.0` and Mathlib commit `56a005855ea17e0b0958f73ec801ae140b0a1679`.

Local status: **source downloaded and entry points inspected; not compiled,
replayed, or independently verified here**. Lean and Lake were not installed
when checked. The published verification report remains external evidence.
The upstream checkout has not been modified.

Reading all proof internals is not a prerequisite for a small software
experiment. We should identify the precise result an algorithm needs, then
check its connection to the exported theorem and existing literature.

## Proposed next software milestone

Investigate modular square roots when many inputs share one prime modulus.
For example, modulo 13, both 6 and 7 square to a remainder of 10.

Candidate API: a reusable prime-field context with `sqrt(a)` and
`sqrt_many(values)`. Investigate whether reusing modulus-specific setup,
including the quadratic non-residue search, helps repeated calculations.
This is an engineering hypothesis, not a claim of a new algorithm or a speedup.

Success means a documented implementation with exhaustive small-case checks,
verified returned roots, explicit behavior when a root does not exist, and
reproducible comparisons against established software. Measure initial setup
separately from repeated calls, and report whether any advantage survives on
fresh inputs. A tighter GRH bound alone does not make a sequential search
terminate earlier when it would already find the same witness.

The implementation and first benchmark are complete. See [Experiment 002](../results/experiment-002/REPORT.md) for the source trace and results.
