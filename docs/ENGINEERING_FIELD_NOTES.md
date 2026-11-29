# What can a software engineer take from the Riemann proof?

28 November 2026 · Reading time about six minutes

The square-root project produced usable Python code and a measurement on this machine. The method has published precedents. The most promising idea we investigated next came from the middle of the Lean proof. Its authors repeatedly choose a map that adds independent information. We tried that principle on a familiar engineering task: choosing test inputs for a checksum implementation. Both experiments have narrow conditions under which someone can use the result.

## 1. When the square-root library earns its keep

Imagine that a research program must solve thousands of equations of the form `x*x % p == a`. The values of `a` change, but the prime `p` stays the same. A developer can prepare the field once and keep calling the same object.

```python
from riemann_lab.square_roots import PrimeField

field = PrimeField(13)
field.sqrt_many([10, 2, 0])  # [6, None, 0]
```

The number 6 works because 36 leaves remainder 10 on division by 13. The other root is 7. The function chooses the smaller one consistently. For 2 there is no root. For 0 the answer is 0. That distinction matters to a caller checking `if root is None`.

When the modulus requires the general square-root algorithm, setup finds a non-square and prepares a table of its powers. These depend entirely on the modulus. Reusing them and validating the prime once removes repeated work. The engineering idea predates the recent proof. Appendix I.4 of RFC 9380, published in 2023, gives an algorithm with a field-specific non-square and a power of that non-square among its constants. Our Python routine uses variable-time operations. For secret inputs, use a vetted cryptographic implementation appropriate to the protocol. [RFC 9380, Appendix I.4](https://www.rfc-editor.org/rfc/rfc9380.html#appendix-I.4)

| Question | Answer supported by our experiment |
| --- | --- |
| How much did reuse save? | On 12 batches of 64 values, 4.33 ms including setup versus 11.52 ms preparing a field for each input. |
| How did SymPy compare? | Its general-purpose calls took 23.17 ms on those same inputs. The 5.35× ratio is specific to that comparison. |
| Which inputs can I give the library? | Python integers and a prime modulus smaller than 2^64. Composite moduli need different handling. |
| How much else will it speed up? | Only the time spent in this operation can be saved. If this operation takes 1% of total runtime, even eliminating it entirely saves at most 1%. |
| What would I measure before adopting it? | End-to-end time on my own data, including setup, against my existing implementation. |

The correctness evidence includes an exhaustive small-prime test and comparisons on larger primes. The Python implementation has not undergone formal verification. The first lab experiment provides a counterexample to the idea that a mathematical guarantee automatically yields faster software: our primality implementation took about 400 times as long as SymPy on the held-out prime inputs. [Square-root measurements](../results/experiment-002/REPORT.md) · [Primality measurements](../results/experiment-001/REPORT.md)

## 2. Was the number 23 a discovery?

We found a sharp answer to a *finite* question. Among the 3,257 primes below 65,536 that equal 1 modulo 4, the largest first positive non-square was 23. Just one prime in this range required it, 53,881. For a 16-bit implementation needing this setup, the nine primes from 2 through 23 are sufficient candidates. The lab's current implementation also supports larger primes and uses a sequential search.

There is direct historical evidence for the record-holder. OEIS A102295 lists 53,881 followed by 87,481 in a sequence about **absolute** least non-residues, attributed to David Harden in 2005. The connection is precise. For primes equal to 1 modulo 4, −1 is a square, so changing the sign of a candidate preserves its square status. For primes equal to 3 modulo 4, −1 itself is a non-square. Thus the absolute-value records above 1 concern exactly the difficult class in our census. Our runs give an independent enumeration, a histogram and a check on the exceptional modulus. We have no basis for claiming historical priority. [Original sequence and author comments](https://oeis.org/A102295/internal) · [Saved census](../results/experiment-002/measurements.json)

GRH enters at a different point. A published corollary bounds the first non-square below the square of the natural logarithm of p, for prime p ≥ 5 under Dirichlet GRH. This tells a program how far it might need to search. Each witness we find can be checked directly with modular arithmetic. For the 16-bit census we could afford to try every eligible modulus, so that finite result stands independently. [Lamzouri, Li and Soundararajan, Corollary 1.1](https://arxiv.org/pdf/1309.3595)

## 3. A useful passage inside the Lean proof

In the readable edition, open `grh/src/New/Spanning/SecondMoment/FewTranslates.lean`. The quantity to watch is *codimension*, the number of independent directions still missing. At line 404 the authors give a condition on a collection of maps under which adding one map's image cuts the missing dimension by a definite fraction. At line 431 they iterate that step. At line 479 they bound how many maps suffice to span almost everything. The argument assumes finite-dimensional complex vector spaces and a specific distribution condition called `IsSpread`. It is an existence proof. Finding a suitable map cheaply in a particular program is a separate question. [FewTranslates.lean](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/FewTranslates.lean#L404)

This passage contributes to the larger proof. The call to `exists_few_le_finrank_iSup_range` in `ShortAndEnough.lean` feeds the result named `enough_forms`. Then `MainInequality.lean` uses that result to select enough independent images when comparing upper and lower bounds on a volume. Reading this slice gave us a design question without rebuilding the proof: when do many recorded inputs contain the same information as a small spanning set? The source trace is at pinned commit 72fead10. [ShortAndEnough.lean](https://github.com/lsernau/grh-lean/blob/72fead10/grh/src/New/Reduction/ShortAndEnough.lean#L421) · [MainInequality.lean](https://github.com/lsernau/grh-lean/blob/72fead10/grh/src/New/Reduction/MainInequality.lean#L94)

## 4. A software experiment you can run today

Suppose you maintain a binary format and are replacing its CRC-32 checksum routine. For a fixed message length and initialization, a CRC is *affine over bits*. Each input bit contributes a fixed XOR pattern to the output, plus a fixed offset. In the familiar CRC update loop, shifting is linear and XORing a fixed polynomial when one bit is set is also linear in that bit. Constant initialization and final XOR supply the offset. The gzip specification supplies a reference algorithm. [RFC 1952, Appendix 8](https://www.rfc-editor.org/rfc/rfc1952.html#section-8)

For two-byte inputs, there are 16 independent input bits. If you can choose any fixtures you want, the all-zero message and the 16 one-bit messages suffice to distinguish any two affine implementations. What if you must choose from existing captures? Our helper reads fixed-width payloads in order and keeps each one that adds an independent direction. It appends a constant bit before XOR elimination to account for the offset. The number retained tells you exactly how much of the input space your captures span.

**Why the check works.** Write the difference between the two outputs as `A*x XOR b`. Adding a constant 1 to each input makes this expression linear in the extended input. If the difference is zero on a basis, it is zero on every XOR combination of the basis vectors. For two-byte messages, rank 17 therefore covers every input. A smaller rank covers the affine span of the supplied captures. This argument is elementary binary linear algebra. The Lean passage suggested which property to measure. Our guarantee comes from this separate argument.

We used 256 reproducible synthetic fixtures and retained 17. An independent enumeration confirmed that they span all 65,536 two-byte messages. We then ran the implementations on that entire domain and compared them with Python's zlib CRC-32.

| Implementation compared with zlib | Disagreements on 17 fixtures | Disagreements on all 65,536 |
| --- | ---: | ---: |
| Bit-by-bit CRC-32 | 0 | 0 |
| CRC using a different polynomial | 17 | 65,535 |
| CRC with a deliberately wrong answer only at hex FFFF | 0 | 1 |

The last row is the most important result for deployment. An input-specific special case breaks the affine assumption. A passing basis suite can miss it completely. Real parsers often branch on headers, lengths or special bytes. Keep those behavioral tests. Use the selector for a checksum or other fixed-width transformation whose affine structure you can establish independently. This experiment measured how many fixtures are needed under that contract. It did not measure CI latency or savings on production captures.

```python
from riemann_lab.affine_fixtures import select_fixtures

# Four two-byte captures. The fourth adds no independent information.
captures = [bytes.fromhex(s) for s in ("0000", "0001", "0002", "0003")]
selected = select_fixtures(captures, width_bytes=2)
assert len(selected) == 3  # enough for this plane; full coverage would need 17
```

From the lab folder, run `python3 -m benchmarks.affine_crc` to reproduce the comparison. The JSON includes the input fixtures, selected subset, full-domain checks and source hashes. [Selector](../riemann_lab/affine_fixtures.py) · [Recorded experiment](../results/experiment-003/record.json)

## 5. What would justify another step?

Both examples use established mathematics. The deliverables are a reusable implementation, a small selector and evidence of where each applies. Neither experiment establishes a new theory or a general performance breakthrough.

The cheapest next test would use a real corpus of equal-length checksum fixtures for one system. Record which behaviors the fixtures are required to test, measure their affine rank, and compare replay time before and after selection for the checksum-only job. Keep length, framing and error-handling tests as separate obligations. If the corpus has little redundancy or checksum replay takes negligible time, stop there. That decision needs one representative workload and timings. More proof-source reading alone cannot answer it.
