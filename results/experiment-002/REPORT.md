# Reusing a prime field for square roots

Given many values and one prime modulus, prepare the field once. The Python implementation accepts primes below 2^64, checks primality on construction, returns the smaller root, checks each calculated root by squaring, and returns None for a non-square. Variable-time arithmetic suits research uses. The public SymPy baseline also supports composite moduli.

## Batch experiment

We froze 12 prime moduli and 64 uniform inputs per modulus before timing. The primes have 16, 32, or 63 bits, crossed with four possible exponents of 2 in p−1 (1, 2, 4, 8). Every output agreed with SymPy. Each entry below sums the per-field median of five timed runs, with method order shuffled. All methods use the same Python process and inputs. Reference generation warmed the library before timing.

| Method | Total over 12 fields |
| --- | ---: |
| Construct one field per batch, setup only | 0.148 ms |
| Process batches with fields already built | 4.221 ms |
| Construct a field and process its batch | 4.331 ms |
| Construct and validate a fresh field per input | 11.517 ms |
| Call SymPy 1.14.0 sqrt_mod per input | 23.168 ms |

On this machine and workload, preparing once per batch took 2.66× less time than preparing per input (ratio of fresh to batch times), and the public SymPy calls took 5.35× the cold batch time. Comparisons include primality validation in each new context. These runs measure the combined effects of specialization and reuse. They do not isolate how much time any particular cached power saves. Microsecond-scale setup timings are noisy. Larger moduli and other libraries or workloads may change the ratios.

## A sharp finite bound anyone can reproduce

For each prime p below 65,536 with p ≡ 1 mod 4, we found the first integer z ≥ 2 with z^((p−1)/2) ≡ −1 mod p (Euler's criterion for a quadratic non-residue). These are the fields in this implementation that require a search. Across all 3,257 such primes the largest first witness is **23**. Exactly one prime needs 23, namely **53,881**. For that prime we independently enumerated squares and verified that every integer 1 through 22 is a square modulo p, while 23 is absent. The full histogram is in measurements.json.

This gives a finite setup rule independent of GRH: for these fields, the nine primes from 2 through 23 suffice. The least positive non-residue must be prime, since a product of two nonzero squares modulo a prime is itself a square. The census is exhaustive computational evidence within the stated range. No novelty claim or extrapolation beyond it is needed. The routine itself supports larger primes through a bounded sequential search.

## From the proof to the implementation

At pinned revision 72fead10, follow these declarations in grh-compact/src/New/Main.lean:

1. Line 121, star_inequality bounds a weighted remainder.
2. Line 149, eventually_primeError_le_rpow uses that inequality to bound the prime error for sufficiently large inputs. Its eventual quantifier alone supplies no explicit cutoff for our program.
3. Line 174, New.grh uses that error estimate and a nonvanishing criterion. Line 194 uses the functional equation to put zeros in the critical strip on the critical line. The public declarations are in grh-compact/src/Main.lean.

The explicit search bound comes from [Lamzouri, Li and Soundararajan, Corollary 1.1](https://arxiv.org/pdf/1309.3595). For prime p ≥ 5, under Dirichlet GRH, the first non-residue is below (ln p)^2. Our cap bit_length(p)^2 safely exceeds that bound. The program checks the witness with integer arithmetic, and a failed search raises an error. The proof enters the reasoning about worst-case setup. The runtime saving comes from doing the same setup once. This source trace was inspected locally, and the bridge from the published corollary to Python has no local Lean verification.

## Reproduce

From the lab folder run `python3 -m benchmarks.square_roots results/my-sqrt-run` with an unused output directory. The frozen inputs are in benchmarks/sqrt_inputs.json. The output contains raw timings, runtime versions, source and data hashes, and the finite census.
