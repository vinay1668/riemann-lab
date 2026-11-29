# From a published guarantee to an executable limit

## What we need from the literature

Miller's primality test checks whether modular arithmetic exposes an integer as
composite. A failing round supplies a witness to compositeness without assuming GRH.

The GRH-dependent result used here is the explicit Miller/Bach bound: a composite
integer has a compositeness witness no larger than `2 * (ln n)^2`. The relevant
generalization concerns Dirichlet L-functions, not only the ordinary Riemann zeta
function. See [SOURCES.md](SOURCES.md) for the original references and access limits.

For each odd input that survives small-factor and square checks, we test every
integer base from 2 through an integer upper bound, inclusive. Base 1 never exposes
compositeness. If the bound exceeds `n-2`, testing every base 2 through `n-2` is
sufficient; multiples of n and bases congruent to 1 or -1 are uninformative.

The successful exhaustion verdict retains `prime_under_grh`. Small primes
recognized directly have verdict `prime`; an exhausted work budget is `inconclusive`.

## Two integer-only translations

Let `b = n.bit_length()`. Then `n < 2^b`, hence `ln n < b * ln 2 < b`.
The simple conservative choice is:

```text
limit = 2 * b^2
```

A tighter safe choice comes from a rational upper bound on `ln 2`.
Using the convergent power series for `2 * atanh(1/3)`:

```text
ln 2 = 2 * sum[k>=0] (1/3)^(2k+1) / (2k+1)
     < 2/3 + (2/3) * sum[k>=1] (1/3)^(2k+1)
     = 2/3 + 1/36
     = 25/36
```

The inequality is strict because the later denominators exceed 3. Therefore:

```text
2 * (ln n)^2 < 2 * (25*b/36)^2 = 625*b^2 / 648
limit = ceil(625*b^2 / 648)
      = (625*b*b + 647) // 648
```

Both variants cap the final limit at `n-2`. Upward rounding ensures we never
accidentally exclude a required base. The rational version is an elementary
implementation improvement over our intentionally loose baseline; it is not
a new theorem or necessarily the tightest practical implementation of Bach's bound.

## A round in software terms

Write `n-1 = d * 2^s`, where d is odd. For a base a, compute `a^d mod n` and repeatedly
square modulo n. If the expected prime-compatible pattern never appears, a proves
n is composite. Python's three-argument `pow(a, d, n)` does the modular exponentiation
without first constructing the enormous integer `a^d`.

Passing one or seven rounds is not the same as passing every required base. The
seven-base screen uses a fixed list and has no randomly sampled-round probability
claim. It intentionally reports `probable_prime` when no witness is found.

## What testing establishes

- An independent sieve checks every input from 0 through 10,000.
- SymPy supplies definitive comparisons for selected and random inputs below 2^64.
- Deliberately misleading composites exercise false-positive screening behavior.
- Budget tests check that incomplete searches never claim primality.
- High-precision numerical checks audit the integer bounds at bit-size boundaries.

These are software checks, not a proof of all Python behavior. We have not
formalized the chain from the reported GRH theorem to the Miller/Bach consequence
and then to this executable implementation. Connecting that chain in Lean would
be a separate project with its own verification and resource requirements.
