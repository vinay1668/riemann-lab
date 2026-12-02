# Source register

Checked through web browsing on **2026-11-28**. This is a dated snapshot, not an
automatically updated status page. Summaries below are paraphrases. No remote
code or proof archive was executed in this project.

## RH and GRH proof reports

1. [Lean FRO / Mathlib joint statement, 21 November 2026](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/).
   The authors endorse the statement and formal proof after compilation,
   theorem-statement comparison, and independent proof checking.
   This is evidence about their checks, not a check performed by our repository.

2. [Andrew Sutherland, MIT: shortened proof verification](https://math.mit.edu/~drew/shortgrh/).
   The page reports checks of RH and GRH for Dirichlet L-functions, references the
   source commit `72fead10`, and was updated 27 November 2026. Its scope matters:
   we do not infer GRH for every possible L-function. It also reports a formally
   checked explicit prime-related error bound, a possible later research lead.

3. [Clay Mathematics Institute: Riemann Hypothesis](https://www.claymath.org/millennium/riemann-hypothesis/).
   The page labels the problem **Active** when checked. We keep that administrative
   status distinct from the independently reported formal checks.

## Computational consequences

4. [Gary L. Miller, Riemann's Hypothesis and Tests for Primality (1976), author-hosted PDF](https://www.cs.cmu.edu/~glmiller/Publications/Papers/Mi76.pdf).
   Primary algorithm paper: deterministic polynomial-time primality testing under
   the relevant extended Riemann hypothesis. The algorithm is historical; we are
   not claiming the recent proof discovered primality testing.

5. [Eric Bach, Explicit bounds for primality testing and related problems (1990), DOI](https://doi.org/10.1090/S0025-5718-1990-1023756-8).
   Original source of the explicit `2*(ln n)^2` witness bound. The publisher
   blocked our browser with HTTP 403, so we did not inspect the original full
   paper in this session. The explicit subgroup bound is corroborated in the
   primary paper below; completing a direct audit of Bach's original statement
   remains on the research checklist.

6. [Lamzouri, Li, Soundararajan, Conditional bounds for the least quadratic non-residue and related problems, v3 (2016)](https://arxiv.org/pdf/1309.3595).
   Primary paper. Introduction §1.1 restates Bach's explicit subgroup bound.
   Corollary 1.1 gives a GRH-dependent bound below `(ln q)^2` for the least
   quadratic non-residue of a prime q >= 5. Corollary 1.2 bounds the first prime
   in a reduced residue class for q > 3. These are our second and third candidate
   consequences. We use the versioned PDF as the mathematical reference.

## Software reference

7. [SymPy 1.14 number-theory documentation: isprime](https://docs.sympy.org/latest/modules/ntheory.html#sympy.ntheory.primetest.isprime).
   Documents definitive answers for n < 2^64, and a probable-prime method above
   that range. All benchmark inputs stay below 2^64. SymPy labels and generates
   benchmark data, so we supplement it with an independent sieve in the tests.

## Research patterns informing later work

8. [AlphaEvolve, Google DeepMind](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/).
   An example of generated programs evaluated against explicit metrics. We borrow
   the experiment-and-evaluate pattern, not its proprietary implementation.

9. [AlphaDev, Google DeepMind](https://deepmind.google/blog/alphadev-discovers-faster-sorting-algorithms/).
   A precedent for AI-discovered routines reaching a software library. Its
   published performance figures do not predict what this project can achieve.

Experiment 002 used Corollary 1.1 of source 6 for odd primes at least 5, with an integer upper bound in code. The [local proof trace and finite census](../results/experiment-002/REPORT.md) document which conclusions depend on that corollary. The performance baseline is the public [SymPy sqrt_mod API](https://docs.sympy.org/latest/modules/ntheory.html#sympy.ntheory.residue_ntheory.sqrt_mod).

Experiment 003 and the novelty review are documented in [Engineering field notes](ENGINEERING_FIELD_NOTES.md). Primary comparisons include RFC 9380 Appendix I.4 (field-specific Tonelli–Shanks constants), Harden's OEIS A102295 (absolute least non-residue records), and RFC 1952 Appendix 8 (CRC-32). The proof-source lead is FewTranslates.lean in the readable edition at 72fead10. Its spread hypothesis applies to complex linear maps. The checksum selector uses a separate binary affine-span argument.

## Few translates in both editions

At commit `72fead102f663d5c7a407964a13dc0cf9d977207`, compare the readable `IsSpread.exists_few_le_finrank_iSup_range` (line 479) with compact `exists_few_translates` (line 97). The budget calculation uses the shared spread definition and the readable rank identity `finrank_sup_range_add_finrank_comap` for finite-dimensional complex linear maps, specialized to positive dimensions with source dimension at most target dimension. It is a local derivation checked with Python tests. The statements, assumptions and prior work are recorded in the [budget walkthrough](SPAN_BUDGET.md). [Pinned readable source](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/FewTranslates.lean#L395) · [Pinned compact source](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh-compact/src/New/Heights/OneDeterminant.lean#L90)

## Schoenfeld bound for LCM size

The [independent verification report](https://math.mit.edu/~drew/shortgrh/) records the compact proof at 72fead10 combined with schoenfeld-rh-lean at 0e52d7b1. The theorem bounds |ψ(x) − x| strictly by √x ln²(x)/(8π) for real x ≥ 73.2. The reported equivalence with ordinary RH applies to this original universal statement. The Python command uses a weaker rounded enclosure on integer inputs. [Earlier finite-range work by Büthe](https://arxiv.org/abs/1410.7015).
