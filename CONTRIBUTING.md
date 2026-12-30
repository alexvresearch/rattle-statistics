# Contributing to Rattle Statistics

## Run the checks

Use Docker with Linux x86-64 and AVX2. On Apple silicon it runs under
translation. The [runner](run) pins the Rattle image and streams the source
into it. To use your own build of the compiler instead, set
[`RATTLE_SOURCE`](docs/install.md#use-a-compiler-that-you-built).

| Command | What it checks |
| --- | --- |
| `./run test` | [Distributions](tests/distributions.rt) and [special functions](tests/special.rt) against exact values, [tests and intervals](tests/hypotheses.rt) against exact fractions and in 2,000 random trials, and the rest |
| `./run test-optimized` | Run the same tests with `-O3` and check their assertions. |
| `./run prove` | The proofs of the whole library |
| `./run check` | Tests, examples and proofs |
| `./run benches/speed.rt` | [Times of common tasks](benches/README.md) |

Tests, examples and benchmarks are built without proofs, and the compiler
prints a note about it. Check the exit status of `./run prove` for the library.

[reference.py](tests/reference.py) and [exact_reference.py](tests/exact_reference.py)
work out the exact values with Python's own `decimal` and `fractions`.

## Change or add something

1. Write what it returns in [specs](specs) first. Every function has a contract, without exceptions.
2. Add it to the [tests](tests), with values from somewhere else. A contract names a formula, and only a test shows that it is the right one.
3. Try extreme parameters. That is where digits get lost.
4. Update the [API reference](API.md) and the [changelog](CHANGELOG.md).

The code is plain Rattle. No file uses the Rust dialect.

## Proof coverage

Every function has a proved contract, public or not. The proofs also rule out
bad indices, integer overflow, endless loops and panics.

| Part | What is proved |
| --- | --- |
| [Summaries and quantiles](specs/Samples.antt) | Every step of each update, merge and answer, and that a sorted sample holds the same values |
| [Special functions](specs/Special.antt), [distributions](specs/Distributions.antt), [counts](specs/Counting.antt) | Every result as a chain of 64-bit operations, with the rounds of each series and search |
| [Paired observations by group](specs/Panel.antt) | Group selection, row order, pair updates and missing-data errors |
| [Two-arm planning](specs/Planning.antt) | Both normal tails and the first qualifying size, including rejection of every smaller positive size |
| [Maximum likelihood fits](specs/Fitting.antt) | Support checks, estimator formulas, gamma and Weibull scores and bisection steps, constructor results |
| [Random numbers](specs/Randoms.antt) | Every draw and the state after it. A permutation holds each row once |
| [Tests](specs/Hypotheses.antt), [rank tests](specs/Ranking.antt), [exact tests](specs/Exact.antt) | The statistic, the freedom, the probability and every error. Ranks count the smaller and equal values of the sample |
| [Intervals](specs/Intervals.antt), [shapes and densities](specs/Describing.antt) | Both ends, each bin, and every step of a sum |

[Contrast references](tests/contrasts_reference.py) fit indicator columns
by NumPy least squares and use SciPy Student tails. The [public tests](tests/contrasts.rt)
check pair order, shared variance, degrees of freedom, raw and adjusted
probabilities, and both limits for unequal group sizes.

[Planning references](tests/power_reference.py) use Python’s NormalDist to check power at the crossing and one size below it.

[Gamma references](tests/gamma_reference.py) maximize the profile log
likelihood directly by ternary search in Decimal arithmetic. The
[tests](tests/gamma_fit.rt) compare shape, scale and the product of densities.

[Weibull references](tests/weibull_reference.py) use 50-digit decimal
Newton iteration on unscaled lifetimes. The [tests](tests/weibull_fit.rt)
check shape, scale and the product of densities against those results.

The [exact Mann-Whitney tests](tests/mann_whitney.rt) compare all splits
of two through eight observations against a separate rank-sum calculation.

The [integral tests](tests/integrals.rt) compare the truncated normal and
von Mises laws with [integrals of 50 digits](tests/integral_reference.py), and
follow every quantile back to its probability.

The [triangular tests](tests/triangular.rt) compare moments, density, tails
and quantiles against [SciPy](tests/triangular_reference.py) for a peak in
the interior and at each endpoint. They also replay seeded draws and check
the final generator state.

The [Kendall tests](tests/kendall.rt) check the coefficient under ties on
one or both axes and compare all exact alternatives to [SciPy
references](tests/kendall_reference.py), including the eight-row limit.
[Asymptotic references](tests/kendall_test_reference.py) cover ties on both axes.

The [sampled tests](tests/sampled.rt) compare 20,000 random assignments with
the exact tests, and check extreme results, ties and seeds.

The [permutation tests](tests/permutation_mean.rt) compare all three tails
against independent subset masks and integer sums for every nonempty split
through eight observations, including repeated values and unequal groups.

The [paired sign-flip tests](tests/sign_flip.rt) compare all three tails to
integer sums under every sign pattern through seven observations. The
fixtures include ties, zeros and a mean whose unscaled sum would overflow.

The [exact signed-rank tests](tests/wilcoxon.rt) enumerate all sign patterns
through seven observations independently with integer masks. They check both
inclusive tails and the two-sided probability for every pattern.

The bootstrap callback proof assumes the supplied statistic meets its callback
contract for any input slice. It specifies the rows passed to each call, the
first failed score, the generator state and the sorted scores on success.
The [scalar](tests/bootstrap_by.rt) and [paired](tests/paired_bootstrap.rt)
tests replay means and medians on the same nine seeded samples.

### What is not proved

- How near a rounded result is to the real one. The [tests](tests) measure it.
- That a formula fits your question. The [guide](docs/README.md#choose-a-test) says what each test assumes.
- That the generator's numbers look random. It is [xoshiro256++](https://prng.di.unimi.it/), which others have tested at length.
- That a larger float has a larger key when values are ranked. The contracts name the key by its bits, and the tests check the order.
- Which NaN a result is. The contracts treat them all as one.
- Speed and memory. The proofs rely on the toolchain and its standard library.
