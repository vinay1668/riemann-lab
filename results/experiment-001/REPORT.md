# Experiment 001: does a GRH guarantee make primality testing competitive?

Run: `20261128T132116Z-ebc96be3`. Python 3.14.4, SymPy 1.14.0.

## What we did

We tested two implementations of Miller's GRH-based stopping rule, a seven-base screen, and SymPy's established primality function. The rational bound is a tighter implementation of the same published guarantee; it is not a new number-theory theorem.

Dataset: 261 fixed inputs, 16–64-bit generated cases plus edge cases and pseudoprimes; 7 measured repetitions per algorithm/input after warmup.

## Measured results

These are sums of per-input median runtimes, not the wall time of the whole experiment. Read the prime and nonprime groups separately: composites often exit early.

| Split | Inputs | Algorithm | Cases | Total median time (ms) | Bases tested | Mismatches |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| exploratory | nonprime_inputs | fixed_base_screen | 89 | 0.278 | 72 | 0 |
| exploratory | nonprime_inputs | miller_grh_conservative | 89 | 0.324 | 95 | 0 |
| exploratory | nonprime_inputs | miller_grh_rational | 89 | 0.326 | 95 | 0 |
| exploratory | nonprime_inputs | sympy_isprime | 89 | 0.278 | 0 | 0 |
| exploratory | prime_inputs | fixed_base_screen | 50 | 0.806 | 329 | 0 |
| exploratory | prime_inputs | miller_grh_conservative | 50 | 558.837 | 136919 | 0 |
| exploratory | prime_inputs | miller_grh_rational | 50 | 270.126 | 66041 | 0 |
| exploratory | prime_inputs | sympy_isprime | 50 | 0.672 | 0 | 0 |
| heldout | nonprime_inputs | fixed_base_screen | 76 | 0.279 | 65 | 2 |
| heldout | nonprime_inputs | miller_grh_conservative | 76 | 0.470 | 109 | 0 |
| heldout | nonprime_inputs | miller_grh_rational | 76 | 0.468 | 109 | 0 |
| heldout | nonprime_inputs | sympy_isprime | 76 | 0.278 | 0 | 0 |
| heldout | prime_inputs | fixed_base_screen | 46 | 0.845 | 322 | 0 |
| heldout | prime_inputs | miller_grh_conservative | 46 | 580.594 | 141010 | 0 |
| heldout | prime_inputs | miller_grh_rational | 46 | 278.364 | 67997 | 0 |
| heldout | prime_inputs | sympy_isprime | 46 | 0.696 | 0 | 0 |

## What the evidence says

- exploratory: the rational bound used 51.8% fewer primality-test bases on prime inputs. Conservative/rational runtime ratio: 2.07×; rational/SymPy runtime ratio: 401.92×. A ratio above 1 means the numerator is slower.
- heldout: the rational bound used 51.8% fewer primality-test bases on prime inputs. Conservative/rational runtime ratio: 2.09×; rational/SymPy runtime ratio: 399.80×. A ratio above 1 means the numerator is slower.
- GRH implementations and SymPy: 0 classification disagreements and 0 inconclusive results.
- The fixed-base screen accepted 2 tested composites as probable primes. That is why its success verdict is deliberately weaker.
  - `341550071728321` (heldout, pseudoprime).
  - `3825123056546413051` (heldout, pseudoprime).

**Decision:** the tighter bound improves our baseline, but this run does not justify replacing SymPy for primality testing. Investigate another computational consequence before investing in a faster implementation language.

## Limits and trust boundary

- All inputs are below 2**64, where SymPy documents definitive answers. Larger-number performance is unmeasured.
- Labels and generated primes use SymPy. The unit tests also use an independent sieve for small integers.
- Both GRH variants share a round implementation. Agreement between them alone is not independent validation.
- The screen has weaker guarantees. Its speed is not a like-for-like substitute for a proof.
- Algorithm order is shuffled per repetition; timings include Python calls/result construction, exclude input generation/imports, and have no CPU isolation. Small timings are noisy.
- Held-out inputs were frozen before timings and were not used to choose the rational bound. They are visible for reproducibility and will need replacement for future tuning.
- Published proof-verification reports are sources, not checks run by this repository. The chain from the reported GRH theorem through the literature to this Python implementation has not been formally verified. `prime_under_grh` preserves that assumption boundary.
- No new theorem or globally fastest algorithm is claimed.

## Next experiment

Study bounded searches for quadratic non-residues (Lamzouri–Li–Soundararajan, Corollary 1.1), then examine their role in modular square roots. Confirm the exact assumptions, compare existing methods, and keep mathematical guarantees separate from observed average performance.

## Reproduce and inspect

From the project folder:

```bash
python3 -m riemann_lab experiment --seed 20261128 --samples 8 --repeats 7
python3 -m unittest discover -s tests -v
```

`cases.json` freezes inputs; `measurements.csv` contains each input/algorithm and all raw timings; `summary.json` contains aggregates; `metadata.json` records parameters, source hashes, and environment. Source references and the proof-status snapshot are in `../../docs/SOURCES.md`.
