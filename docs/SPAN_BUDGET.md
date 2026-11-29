# How many measurement configurations are enough?

Imagine a calibration job with 100 independent signal directions. Each configuration lets you excite up to ten directions at once. Two configurations may cover much the same ground. You would like to know whether a budget of 38 configurations could possibly come with a guarantee of covering 88 independent directions.

The two editions of the Lean proof contain a lemma about precisely this kind of overlap. The new Python command turns an intermediate step of its argument into a calculator. It answers a planning question for families of complex linear maps with a known spread property. You can run it without building Lean or calling a model.

```sh
cd riemann-lab
python3 -m riemann_lab span-budget --source-dim 10 --target-dim 100 --spread 3/100 --maps 38
```

The answer is **at least 88 independent directions with a suitable choice of at most 38 configurations**, provided the family has the stated spread. Choosing 38 configurations arbitrarily gives no such assurance. The two dimensions come from the model of the system. The spread value needs separate justification.

## Where the idea occurs in the proof

Each configuration is a linear map from a source space of dimension `v` into a target space of dimension `w`. Let `F` be the subspace already covered and `r` its dimension. The definition called `IsSpread` requires that for **every** such subspace, at least one available map sends at most `v × ((1 + r/w)/2 + η)` independent input directions into that subspace. The smaller the error `η`, the more the definition demands of the available maps. If all configurations repeat the same ten directions, take those directions as `F`. Every map then sends all ten input directions into `F`, contradicting the bound of 5.8 at `η = 0.03`.

The readable edition proves that adding a map's image gains exactly the source dimension minus the dimension of the preimage of `F`. The compact edition uses the same spread condition under a different theorem name. Both sources discuss greedy covering as prior work. [Readable definition and proof](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/FewTranslates.lean) · [Compact definition and proof](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh-compact/src/New/Heights/OneDeterminant.lean)

## What the calculator does

Start at rank zero. If the spread condition holds, some next map raises the rank by at least

```text
max(0, ceil(v × ((w − r)/(2w) − η)))
```

The ceiling matters because a dimension is a whole number. In the example, the first step gives at least five directions. At rank 87 the formula still promises one more. At rank 94 it promises zero. A particular family may reach rank 100.

The calculator accepts `1 ≤ v ≤ w`, a nonnegative rational spread error, and a nonnegative integer map budget. In this range the next-rank lower bound is monotone in the current rank. Increasing an integer rank by one decreases the quantity inside the ceiling by at most one half. An actual rank higher than our running lower bound therefore preserves the guarantee. The implementation uses rational arithmetic and skips consecutive steps with the same guaranteed gain.

Here is the comparison using the same spread error, source dimension and target dimension throughout. Each row describes an existence guarantee.

| Argument | Configurations allowed | Independent directions guaranteed |
| --- | ---: | ---: |
| Readable edition's final bound | 53 | 68 |
| Compact edition's final bound | 176 | 88 |
| Integer recurrence | 21 | 68 |
| Integer recurrence | 38 | 88 |
| Integer recurrence | 44 | 94 |

For the readable bound use `ε = 0.02`, so `3ε/2 = η = 0.03`. Its count is at most `(5/2)(1 + ln(1/(16ε))) × w/v`. The compact count is at most `5 ln(1 + 1/η) × w/v`. Rounding these upper bounds down gives 53 and 176. The integer recurrence retains the finite dimensions that the published closed-form estimates simplify away. A reduction from 176 to 38 in this table is a tighter upper bound for this input. Measuring a reduction in the cost of a real job would require a workload and a way to select the maps.

## A family you can check by hand

Split 100 channels into ten disjoint blocks of ten. Each available configuration writes directly to the channels in one block. This family even satisfies spread error zero. To see why, project all ten blocks into the space of directions still missing. Together their projected images span its `100 − r` dimensions. Some block therefore contributes at least `(100 − r)/10` independent dimensions, which exceeds or equals the required `(100 − r)/20`. In this example the engineer knows an even better plan from the block layout alone. Using all ten configurations covers all 100 channels.

This illustrates when the calculator earns its keep. It is relevant when you can justify a uniform bound on overlap but do not already have an explicit cheap covering plan. An average overlap on sampled configurations cannot establish the universal spread condition. For a real calibration job the open questions are how to justify that condition, find suitable configurations from the available data, and account for measurement noise. The calculator models exact rank.

## Reproduce the source comparison

```sh
python3 -m riemann_lab proof-compare few-translates
python3 -m riemann_lab proof-compare main-inequality
python3 -m riemann_lab proof-compare one-sided
python3 -m unittest discover -s tests -v
```

`proof-compare` accepts either source declaration's name or a topic above. It prints the live Lean statements, local paths and line numbers. Add `--modules` to inspect the transitive local imports. The pairings were reviewed at revision `72fead102f663d5c7a407964a13dc0cf9d977207`. They link arguments serving a similar purpose. Their hypotheses and constants can differ. For few-translates, the readable edition assumes finite-dimensional complex vector spaces with positive target dimension. The compact source additionally gives the target a complex inner-product structure.

For this pair, the readable file brings in 39 local modules (23,394 physical lines including itself). The compact file brings in 73 (9,784 physical lines including itself). These counts describe the files you would import wholesale. Finding the smallest set of declarations needed to extract a lemma is a separate problem. Lean's existing import-graph tool already provides declaration and module analysis. [Lean import-graph](https://github.com/leanprover-community/import-graph)

## What is original here?

The software contribution is a budget-to-coverage calculator tied to named proof steps, with an edition comparison that explains where its inputs and bounds came from. Greedy covering and rank-nullity are established mathematics. There is also a public reader for the compact proof that already explains this lemma. The sources checked give no basis for a global first or a production savings claim. The derivation uses the local linear-algebra hypotheses alone and can be evaluated independently of the final Riemann hypothesis result. [Wolsey's 1982 paper](https://doi.org/10.1007/BF02579435) · [Existing compact-proof reader](https://nasqret.github.io/riemann-rev/writeup/browse/note-heights.html)

The Python suite compares the calculator with a separate implementation that enumerates allowed integer preimage dimensions for small spaces. It checks arithmetic very close to a rounding boundary and resolves all three declaration pairs in the local checkout. We have tested the implementation and inspected the Lean source. The Python calculation has no machine-checked Lean equivalence proof.
