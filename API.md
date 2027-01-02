# API reference

Import from `statistics`, or from the module that a heading names. Every number
is an `f64` unless it is a count. The [guide](docs/README.md) helps to choose a
test, and says which tail to use.

## Distributions

Each constructor returns `Error::InvalidParameter` for a parameter outside its range.
Shapes and degrees of freedom go up to 1e9.

| Call | Distribution |
| --- | --- |
| `Distribution::normal(mean, deviation)` | The bell curve. |
| `log_normal(mean, deviation)` | Its logarithm is normal, with this mean and deviation. |
| `triangular(low, mode, high)` | Bounded density with a straight line on each side of the peak. |
| `uniform(low, high)` | Equal chances everywhere in between. |
| `exponential(rate)` | The wait for an event that happens so often per unit of time. |
| `gamma(shape, scale)`, `chi_squared(freedom)` | Sums of waits, sums of squares. |
| `beta(a, b)` | A probability, between 0 and 1. |
| `student(freedom)`, `fisher(above, below)` | Of the t and the F statistic. |
| `weibull(shape, scale)`, `pareto(shape, least)` | Lifetimes, and sizes with a heavy tail. |
| `truncated_normal(mean, deviation, low, high)` | The bell curve, kept between two limits. |
| `von_mises(center, concentration)` | An angle in radians. |
| `gumbel(mode, scale)` | The largest of many values. |
| `cauchy(center, scale)`, `logistic(center, scale)`, `laplace(center, scale)` | Bells with heavier tails. |

| Method | Result |
| --- | --- |
| `density(x)` | The height of the curve. |
| `below(x)`, `above(x)` | The probability of at most, or more than, `x`. |
| `quantile(p)`, `quantile_above(p)` | Where `below` or `above` is `p`. |
| `mean()`, `variance()`, `deviation()` | `None` if there is none. |
| `draw(random)`, `sample(count, random)` | One number, or many. |

### Triangular forecasts

`Distribution::triangular(low, mode, high)` requires finite parameters,
a positive finite width `high - low`, and `low <= mode <= high`. An
invalid combination returns `Error::InvalidParameter`. Density is zero
outside the support and peaks at 2 / width. Either endpoint may be the
peak, in which case the density slopes in just one direction.

The mass below the mode is (mode − low) / width. Both tails use the
distances to the original endpoints. The inverse uses square roots,
with `quantile(0)` and `quantile(1)` returning the lower and upper
endpoints respectively. Very small probabilities can still yield an
endpoint when the quantile rounds to it. A draw applies the inverse
to one `Random::uniform()` value. The mean is the average of all three
parameters. With f equal to the mass below the mode, the variance is
width² × (1 − f + f²) / 18.

### Limits, angles and extremes

`truncated_normal` takes the mean and deviation from before the cut.
`mean()` and `variance()` are those of what is left. Either limit can be
infinite. The limits can lie on one side of the mean, any number of
deviations out: the law above 1,000 deviations is as accurate as the one
above zero. Limits that aren't in order, or that leave nothing a float can
hold, give `InvalidParameter`. Every quantile and draw is within the limits.

`von_mises` covers one turn, from `center - π` to `center + π`. Bring angles
into that turn before you ask for a density or a probability. The variance is
that of the angle as a number on the turn. A concentration of zero spreads the
angle evenly, and a large one is close to a normal law with a variance of
1 / concentration.

Both integrate the density by a Gauss-Legendre rule of 60 points for
each part, relative to the largest density in it. The [tests](tests/integrals.rt)
agree with [integrals of 50 digits](tests/integral_reference.py) to 1e-13. Quantiles
and draws search for the place, so a draw takes about ten such integrals.

`gumbel` is the law of a maximum, with `below(x) = exp(-exp(-(x - mode) / scale))`.
For a minimum, negate the values.

## Counts

| Call | How many |
| --- | --- |
| `Counts::binomial(trials, probability)` | Of the trials succeed. |
| `poisson(mean)` | Events happen when this many are expected. |
| `geometric(probability)` | Trials fail before the first success. |
| `negative_binomial(successes, probability)` | Trials fail before so many successes. |
| `hypergeometric(population, marked, drawn)` | Marked ones are among those drawn. |

| Method | Result |
| --- | --- |
| `exactly(k)`, `at_most(k)`, `at_least(k)` | Probabilities. All include `k`. |
| `quantile(p)` | The smallest count with `at_most` of `p` or more. `p` is below 1. |
| `mean()`, `variance()`, `draw(random)` | |

## Maximum likelihood fits

Each function takes a slice of independent observations (`&[f64]`) and returns
a `Result` containing a law you can query or sample. The three fits below use
`describe::moments` in input order and give every observation equal weight.

| Call | Estimate | Constraints |
| --- | --- | --- |
| `fit::normal(values)` | `Distribution` with the sample mean and `std_dev(0)` | Divide by n. The deviation must be positive. |
| `fit::exponential(waits)` | `Distribution` with rate 1 / mean wait and location zero | Nonnegative waits. The rate and its reciprocal must be positive and finite. |
| `fit::poisson(counts)` | `Counts` with the sample mean | Equal exposure, whole counts from 0 up to but excluding 2^64. The mean must be positive and at most 1e9. |

An empty slice returns `Error::Undefined`. Any NaN or infinity returns
`Error::NonFinite` before the support checks. An invalid observation or
constructor parameter returns `Error::InvalidParameter`, including all-zero
waits or counts. Summary errors such as `Error::Overflow` propagate.
The count check uses the supplied floats. It cannot detect precision lost
when converting integers above 2^53 to floats.

### Weibull lifetimes with location fixed at zero

`fit::weibull(values)` takes complete, independent, positive lifetimes.
It returns `Result<fit::WeibullFit, fit::WeibullError>`. A successful fit
contains `shape`, `scale` in the original units, `distribution` and `residual`.
The [aircraft example](examples/weibull_fit.rt) uses the fitted law to
estimate the chance of an interval lasting more than 100 hours.

For each lifetime x, let z = ln(x / max(x)) and w = exp(k z) at shape k.
The signed residual is the profile log-likelihood derivative multiplied by
k and divided by the sample size.

```text
residual = 1 + k (mean(z) - sum(w z) / sum(w))
scale    = max(x) exp(ln(mean(w)) / k)
```

The residual approaches 1 as k approaches zero. The solver checks that
it is nonpositive at 1e9, then bisects the bracket 96 times. A positive
residual moves the lower endpoint up. The final midpoint must have
absolute residual at most 1e-10. This tolerance measures the score,
not the error in the estimated parameters.

| Condition, checked in order | `WeibullError` |
| --- | --- |
| Any NaN or infinity | `NonFinite` |
| Any zero or negative lifetime | `InvalidSupport` |
| Empty, singleton or constant sample | `NoSpread` |
| No bracket within the shape cap or failed residual check | `NoConvergence` |
| The distribution constructor rejects the estimated parameters | `InvalidScale` |

### Gamma observations with location fixed at zero

`fit::gamma(values)` takes independent, complete, strictly positive
observations and returns `Result<fit::GammaFit, fit::GammaError>`.
The fields are `distribution`, `shape`, `scale` in the original units and
`residual`. The scale equals the arithmetic mean divided by shape.

For shape k and sample mean m, the signed residual is k times the
profile log-likelihood derivative per observation.

```text
r        = x / m
loss     = mean(r - 1 - ln(r))
residual = k (ln(k) - digamma(k) - loss)
```

The mean uses values divided by the sample maximum. The loss uses a
series near r = 1 to retain the small departure from a constant sample.
The log minus digamma difference uses recurrence up to 16 and a Bernoulli
expansion through the inverse tenth power. The limiting residual at zero
is 1. The computed residual must be nonpositive at 1e9. The solver bisects
96 times, raising the lower endpoint for positive residuals and lowering
the upper endpoint otherwise. The final midpoint must have absolute
residual at most 1e-10. This checks the approximate score. It gives no
bound on parameter error, especially for nearly constant data.

`GammaError` uses the same checks in the same order as `WeibullError`
above. Nearly constant observations can require a shape beyond the cap
(`NoConvergence`). A scale that rounds to zero or infinity gives
`InvalidScale`. The fit uses constant extra space and linear time.

## Summaries

| Call | Result |
| --- | --- |
| `describe::moments(values)` | A `Moments` of a slice. |
| `Moments::new()`, `push(value)`, `merge(other)` | Build one step by step. Each returns a new one. |
| `count()`, `mean()`, `variance(ddof)`, `std_dev(ddof)` | `ddof` is 1 for a sample and 0 for a population. |
| `PairedMoments::new()`, `push(x, y)`, `merge(other)` | The same for pairs. |
| `x()`, `y()`, `covariance(ddof)`, `correlation()` | Of the pairs. |
| `linear_fit()` | A `LinearFit` with `slope()`, `intercept()` and `predict(x)`. |
| `Quantiles::new(values)` | A sorted copy. |
| `median()`, `quantile(p, q)` | At the fraction `p / q`, with the default method of R and NumPy. |
| `central_interval(p, q)` | Between the quantiles at `p / q` and `1 - p / q`. |
| `Quantiles::bootstrap_means(values, rows)` | Sorted means of resamples that you chose. |

[How they are calculated](docs/summaries.md)

## Covariance matrices

Use `statistics::Covariance` when each observation measures the same variables
in the same order. Start with a complete row, add rows with `push`, and merge
disjoint batches. Each operation returns a new summary and leaves its inputs
available if validation fails.

```rust
use statistics::Covariance;

let early = Covariance::from_row(&[1.0, 5.0]).unwrap();
let late = Covariance::from_row(&[3.0, 1.0]).unwrap();
let both = early.merge(&late).unwrap();
assert_eq!(both.count(), 2);
assert_eq!(both.dimension(), 2);
assert_eq!(both.covariance(0, 1, 1), Ok(Some(-4.0)));
```

`covariance(i, j, ddof)` uses zero-based indices and divides the centered
sum of products by `count() - ddof`. Use 0 for a population and 1 for a
sample. Each diagonal entry is a variance. Both orders of an index pair
read the same stored summary. For p variables, storage, updates and merges
take O(p²) space or work, and a lookup takes O(1) time. Changing the merge
order can change rounding.

| Condition | Result |
| --- | --- |
| First row has no variables | `Error::Undefined` |
| Row or batch width differs | `Error::LengthMismatch` before checking values |
| NaN or infinite measurement | `Error::NonFinite` |
| Combined count exceeds `usize` | `Error::CountOverflow` |
| Either variable index is out of bounds | `Error::InvalidParameter` |
| Count is at most `ddof` | `Ok(None)` |
| Requested covariance overflows | `Error::Overflow` for that entry |

The [matrix test](tests/covariance.rt) compares all nine entries of a
three-variable example with separate paired summaries, using an absolute
tolerance of 1e-12 for both divisors.

## Multivariate normal

Use `statistics::MultivariateNormal` for complete, correlated measurements.
Supply the mean vector and both halves of a covariance matrix in the same
variable order. Keep the law to reuse its factor across points or draws.

```rust
use statistics::{MultivariateNormal, Random};

let law = MultivariateNormal::new(&[5.0, -3.0], &[&[4.0, 2.0], &[2.0, 10.0]]).unwrap();
let score = law.log_density(&[7.0, -8.0]).unwrap();
assert!((score + 6.129636535637401).abs() < 1e-14);
let mut random = Random::new(42);
let draw = law.draw(&mut random).unwrap();
assert_eq!(draw.len(), law.dimension());
```

`new(mean, covariance)` checks exact symmetry and factors the matrix once.
`from_cholesky(mean, lower)` accepts a square lower triangle with explicit
zeros above the diagonal and positive diagonal entries. That factor defines
the covariance L Lᵀ. The caller is responsible for any prior factorization.
See the [Linear Algebra example](examples/linear-algebra/README.md) to merge
complete rows, select a divisor and reuse an external factor.

`log_density(point)` solves L z = point − mean by forward substitution.
For each axis i it subtracts log(√(2π)), log(Lᵢᵢ) and zᵢ²/2 from a running
total starting at zero. `draw(random)` generates one standard normal for
each axis in order, then returns mean + L z. An overflowing draw consumes
the full vector. The law uses O(d²) storage for d variables. Factorization
costs O(d³) work, and reusing a factor, scoring or drawing costs O(d²).

| Condition | Error |
| --- | --- |
| Empty mean and matrix | `Undefined` |
| Incompatible mean, row, matrix or point length | `LengthMismatch` |
| Non-finite input | `NonFinite` |
| Asymmetry, invalid triangle or unresolved pivot | `InvalidParameter` |
| Non-finite arithmetic result | `Overflow` |

Checks stop at the first error in row order. For a supplied covariance,
a pivot must exceed zero and 8 × 2⁻⁵² × d times its input diagonal.
This guard can reject very ill-conditioned positive definite matrices.
A binary64 factorization cannot certify exact positive definiteness.
The contracts fix the calculation and generator state. The
[numerical tests](tests/multivariate.rt) compare one-dimensional densities,
correlated log densities and seeded draws, including scales where forming
a determinant would overflow.

## Paired observations by group

`panel::pairs(rows, group, missing)` returns `Result<PairedMoments, Error>`.
Supply a slice of `panel::Row` with a `usize` group key and two `Option<f64>`
fields, `x` and `y`. A call scans the slice once and ignores other groups.

- Complete rows go into the summary in input order. A NaN or infinity in a
  complete row returns `Error::NonFinite`.
- When either coordinate is `None`, `panel::Missing::Reject` returns
  `Error::InvalidParameter`. `panel::Missing::Omit` skips the whole row,
  including the other coordinate.
- Processing stops at the first error in the selected group. An absent group
  or one with all rows omitted returns an empty summary. `count()` gives the
  number of retained pairs.

For separate nullable columns, use
`panel::column_pairs(keys, xs, ys, group, missing)`. The keys are
`&[Option<i64>]`, both measurements are `&[Option<f64>]` and the group
is an `i64`. The result and coordinate rules are the same as for `pairs`.

- Unequal lengths return `Error::LengthMismatch` before reading any values.
- A missing key cannot be assigned to a group. `Reject` fails that call with
  `Error::InvalidParameter` and `Omit` skips the row. A known different key
  skips both coordinates before any measurement checks.
- Each call scans the three columns together once. Keys stay signed integers,
  so adjacent identifiers above 2^53 remain distinct.

For disjoint batches, start with one `panel::Group::new(key)` per requested
key. Pass these groups to `panel::merge_columns(groups, keys, xs, ys, missing)`
and use the returned `Vec<Group>` as the input for the next batch.

- Lengths are checked even for an empty request. Each requested key gets its
  own scan using `column_pairs`. The first error in request order stops the
  call. The original groups are unchanged.
- Each output keeps its `key`. Its `pairs` are the prior summary merged with
  the batch summary on the right. An absent key leaves the summary unchanged.
  Floating-point rounding can differ from processing all rows in one scan.
- `panel::holm_correlations(groups, alternative)` tests each summary in order
  and returns one Holm-adjusted probability per input position. Repeating a key
  counts another test. An empty request returns an empty vector. A failed
  correlation test stops the entire family, including when a group has fewer
  than three observations or a constant coordinate.

The [DataFrame example](examples/dataframe/main.rt) borrows `RecordBatch`
columns through `int64` and `float64`. These accessors reject type mismatches.
No DataFrame dependency is needed for Statistics itself.

The [sensor example](examples/panel.rt) tests two correlations and applies
Holm's correction in the order the sites were requested.

## Shape: `describe`

| Call | Result |
| --- | --- |
| `skewness(values)`, `kurtosis(values)` | Of the population. A normal distribution has 0 for both. |
| `trimmed_mean(values, part)` | Without this part of the values at each end. |
| `median_deviation(values)` | The middle distance from the median. |
| `weighted_mean(values, weights)` | No weight is below zero. |
| `geometric_mean(values)`, `harmonic_mean(values)` | Of values above zero. |
| `histogram(values, low, high, bins)` | How many lie in each bin. Those outside are left out, and so is NaN. |
| `part_up_to(values, x)` | The part of the values that are at most `x`. |

`Smooth::new(values)` and `Smooth::with_width(values, width)` make a smooth curve, with
`density(x)`, `below(x)` and `width()`.

## Gaussian kernel density for vectors

Use `statistics::GaussianKernel` to estimate a joint density from complete
observations. Supply the **covariance** of each smoothing kernel. In one
dimension, a width of 0.5 means a bandwidth matrix of `[[0.25]]`.

```rust
use statistics::GaussianKernel;

let kernel = GaussianKernel::new(&[&[2.0, 1.0], &[1.0, 3.0]]).unwrap();
let observations: &[&[f64]] = &[&[0.0, 0.0], &[1.0, -1.0], &[1.0, -1.0], &[2.0, 3.0], &[-2.0, 1.0]];
let values = kernel.densities(observations, &[&[0.0, 0.0], &[2.0, 3.0]]).unwrap();
assert!((values[0] - 0.03307942590653527).abs() < 1e-14);
assert!((values[1] - 0.018762424392003214).abs() < 1e-14);
```

`new` checks and factors the supplied bandwidth once using the same
symmetry and positive pivot requirements as `MultivariateNormal::new`.
Choose the bandwidth externally. `densities` borrows the observations
and a block of queries. Each observation contributes once to each query
in input order, including duplicates. The result follows query order.
Use successive slices of a large grid to bound memory. Changing the block
size preserves the order of operations for each query.

For n observations, d coordinates and B queries in one call, factorization
takes O(d³) work and stores O(d²) numbers. Evaluation takes O(n B d²) work
for nonempty blocks. The running totals, replacement totals, one displacement
and one forward solve use O(B + d) extra storage including the result.
There is no n × B table. An empty block still validates the observations.

The calculation accumulates log densities with log-sum-exp, then subtracts
log(n) before exponentiating. A density can round to zero in the tails.
`Error::Overflow` reports non-finite displacements, log densities or final
densities. An empty sample gives `Undefined`, inconsistent row widths give
`LengthMismatch` and non-finite inputs give `NonFinite`. A failed block
returns no partial results.

The [tests](tests/kernel.rt) compare one dimension with `Smooth` and a
correlated grid with a [65-digit calculation](tests/kernel_reference.py)
using a two-by-two inverse. Both fixtures use absolute tolerance 1e-14.
The contracts specify the binary64 fold and its output length. The test
tolerance applies to these fixtures.

## Sample size for two means

`planning::MeanTest::new(difference: f64, variance: f64, alpha: f64)` returns
`Result<MeanTest, Error>`. Plan one fixed-size, two-sided z test of equal means
in independent normal samples with the same **known population variance**.
Each arm gets the same number of observations. Welch's test estimates variances
from the data and needs a different power calculation.

- `power(per_arm: usize) -> Result<f64, Error>` gives rejection probability
  under the specified true difference. Zero observations give `InvalidParameter`.
- `smallest(target: f64, cap: usize) -> Result<Option<(usize, f64)>, Error>`
  scans from 1 through `cap` and returns the first size per arm with computed
  power at least `target`, together with that power. `Ok(None)` means no size
  qualifies, including when the cap is zero. Work grows linearly with the
  number of sizes checked and storage is constant.

Write Q for the standard normal upper tail and c for its quantile at
alpha/2. For n observations per arm let d = |difference| / √variance × √(n/2).
Power is Q(c − d) + Q(c + d), clamped to [0, 1]. A standardized effect
that equals or rounds to zero gives alpha exactly.

Nonfinite differences or variances give `NonFinite`. A nonpositive variance
gives `InvalidParameter`. Both alpha and target must be strictly between 0
and 1, and alpha/2 must remain positive, or the result is `InvalidProbability`.
A nonfinite critical value or standardized effect gives `Overflow`.

## Tests

A test returns an `Outcome` with `statistic`, `freedom`, `error_freedom` and `p`.
A freedom is infinite if the statistic has none. `Error::Undefined` means that the
sample is too small or has no spread. `side` is `Alternative::Greater`, `Less` or `TwoSided`.

| `hypothesis` | Statistic |
| --- | --- |
| `t_test(sample, mean, side)` | t, from a `Moments`. |
| `welch_t_test(a, b, side)`, `pooled_t_test(a, b, side)` | t. The second supposes equal variances. |
| `variance_test(a, b, side)` | F. |
| `anova(groups)` | F, from a slice of `Moments`. |
| `correlation_test(pairs, side)` | Pearson's correlation. |
| `fit_test(observed, expected, fitted)` | Chi-squared. `fitted` parameters came from the data. |
| `independence_test(table)` | Chi-squared, from rows of counts. |

| `ranks` | Statistic |
| --- | --- |
| `rank_sum_test(a, b, side)` | Mann-Whitney's U of `a` with a normal approximation. |
| `signed_rank_test(differences, side)` | Wilcoxon's positive rank sum with a normal approximation. Omits zeros and averages tied ranks. |
| `rank_anova(groups)` | Kruskal-Wallis's H. |
| `kendall_test(x, y, side)` | Kendall’s coefficient with a normal approximation that allows ties. |
| `kendall_tau_b(x, y)` | Kendall’s coefficient with ties, without a p-value. |
| `rank_correlation_test(x, y, side)` | Spearman's correlation. |
| `same_distribution_test(a, b)`, `distribution_test(values, law)` | The widest gap, by Kolmogorov and Smirnov. |
| `ranks(values)`, `rank_correlation(x, y)` | No test: the ranks, and the correlation alone. |

For finite binary64 inputs, the integer keys used by `ranks` preserve
numerical order and equality. This includes subnormal values. Positive
and negative zero share a key and receive the same midrank.
The [order proof](proofs/RankOrder.antt) also shows that counting keys
up to a threshold counts exactly the values at or below it.

| `exact` | Statistic |
| --- | --- |
| `binomial_test(successes, trials, probability, side)` | The successes. |
| `poisson_test(seen, expected, side)` | The events seen. |
| `fisher_exact_test((a, b), (c, d), side)` | The first cell. |
| `permutation_mean(a, b, side)` | Difference of means under all assignments with the original sample sizes. |
| `kendall(x, y, side)` | Kendall’s coefficient and exact test for untied rankings. |
| `sampled_permutation_mean(a, b, rounds, side, random)`, `sampled_sign_flip_mean(differences, rounds, side, random)` | The same tests by random assignments, for samples of any size. |
| `sign_flip_mean(differences, side)` | Mean of paired differences under independent sign flips. |
| `mann_whitney(a, b, side)` | Number of pairs with the value from `a` strictly larger. |
| `wilcoxon(differences, side)` | Wilcoxon's positive rank sum with exact sign probabilities. |

### Fisher test for small rectangular tables

`exact::fisher_table(table)` takes a slice of rows (`&[&[u64]]`) and returns
`Result<FisherTable, Error>`. Use it for a two-sided test of independence
conditional on all row and column totals. For a directional 2 × 2 test use
`exact::fisher_exact_test`. The specialized `exact::fisher_2x3` also accepts
3 × 2 tables by transposition and has different work limits.

The function stops at the first failed check, in this order.

| Stage | Check and error |
| --- | --- |
| Dimensions | Check the number of rows, then the width of the first row. Each must be between 2 and 16 inclusive or the result is `Error::InvalidParameter`. |
| Margins | Check the first row total, then each remaining row in input order. A different width gives `Error::LengthMismatch` before that row is summed. Any row total over 255 gives `Error::InvalidParameter`. |
| Search size | More than 65,536 candidate states gives `Error::InvalidParameter` before evaluating any weights. |
| Weights | Check the observed table first, then the feasible candidates. A binomial coefficient calculation, product or sum exceeding `u64` gives `Error::CountOverflow`, even if the final p-value would fit. |

For C columns, each row except the last contributes `(r + 1)^(C − 1)` choices
when its total is r. Multiply those factors for the search size. The rightmost
cell follows from the row total. The final row follows from the column totals.
Some choices are infeasible. Putting the largest row last can reduce the work.
Empty margins are allowed. An all-zero table has one assignment and p = 1.

Each row has as many label assignments as its multinomial coefficient.
The calculation multiplies successive binomial coefficients within each row
and multiplies the results across rows. It compares these weights as integers,
including ties in the two-sided tail. The specialized 2 × 3 test counts
assignments within columns, so the same p-value can have different numerators
and denominators.

| Field | Meaning |
| --- | --- |
| `tables` | Number of feasible tables |
| `tail` | Weight of all tables no more likely than the observed table |
| `total` | Sum of all feasible weights |
| `p` | Ratio of `tail` to `total` after conversion to `f64` |

The [enumeration proof](proofs/RectangleSpace.antt) covers the search size
and the correspondence between accepted states and tables with the supplied
margins. For a separate check of the weights, run
`python3 tests/fisher_table_reference.py`. This [reference](tests/fisher_table_reference.py)
permutes individual labels for the tiny [test fixtures](tests/fisher_table.rt).
The [clinic example](examples/fisher_table.rt) has 21 feasible tables and
a two-sided p-value of 6/90.

### Fisher test for two rows and three columns

`exact::fisher_2x3(first, second)` takes two triples of `u32` counts and
returns `Result<FisherTable, Error>`. For a 3 × 2 table, pass its columns
as the two triples. The [shipping example](examples/fisher_2x3.rt) compares
damage across three methods.

The test holds both row totals and all three column totals fixed. For column
totals u, v and w and first row (x, y, z), the assignment count is
C(u, x) × C(v, y) × C(w, z). Each feasible table contributes once. The
two-sided tail includes all tables whose count is at most the observed count,
including ties. Integer comparisons avoid rounding near a tie.

| Field | Meaning |
| --- | --- |
| `tables` | Number of feasible tables |
| `tail`, `total` | Assignment counts in the tail and overall, as `u64` |
| `p` | Ratio of those counts after conversion to `f64` |

Empty margins are allowed. An all-zero table has one assignment and p = 1.
Each column total must be at most 255, bounding the search at 65,536 pairs
of free cells. Larger columns return `Error::InvalidParameter`. The binomial
recurrence multiplies before dividing. If any intermediate product or sum
exceeds `u64::MAX`, the call returns `Error::CountOverflow` even if the final
ratio would fit.

### Pairwise contrasts after one-way ANOVA

`hypothesis::contrasts(groups: &[Moments], alpha: f64)` returns
`Result<Vec<Contrast>, Error>`. Supply k independent normal groups with
a common variance. Sizes may differ. Each pair of zero-based indices
`first < second` appears once in lexicographic order, starting with
(0, 1), (0, 2) and so on. The function uses the complete set of groups
regardless of the omnibus F test result.

| Field | Meaning |
| --- | --- |
| `difference` | Mean of the first group minus mean of the second |
| `freedom` | Total count minus k, shared by every pair |
| `variance` | Sum of within-group squared deviations divided by `freedom` |
| `standard_error` | √variance × √(1/n₁ + 1/n₂) for this pair |
| `statistic`, `p` | Difference divided by standard error and its raw two-sided Student probability |
| `low`, `high` | Difference plus or minus the standard error times the Student upper quantile at alpha / (k(k − 1)) |

Pass the full result to `hypothesis::holm_contrasts(rows: &[Contrast])`
for `Result<Vec<f64>, Error>` with Holm-adjusted probabilities in the same
order. The intervals use Bonferroni for simultaneous coverage of at least
1 − alpha. Holm can reject a comparison whose Bonferroni interval includes
zero. Filtering the rows before adjustment changes the family.

Alpha must be strictly between zero and one and the divided tail must stay
positive (`InvalidProbability`). An empty group, fewer than two groups,
no residual degrees of freedom, or zero within-group variation gives
`Undefined`. A singleton is allowed if the other groups provide residual
variation. Unrepresentable variance, statistic or limits give `Overflow`.
Summary and Student distribution errors propagate, including the limit
of 1e9 degrees of freedom. Output size is quadratic in the group count.

### Kendall tau-b

`ranks::kendall_tau_b(x: &[f64], y: &[f64]) -> Result<f64, Error>`
compares every pair of matched rows once. Let C and D count concordant
and discordant pairs. Let X and Y count pairs tied only on x or only on
y. A pair tied on both contributes to none of those four counts.
Positive and negative zero tie.

```text
tau-b = (C - D) / sqrt((C + D + X) (C + D + Y))
```

The calculation takes quadratic time and constant extra space. The limit
of 2^27 rows keeps the pair counts exactly representable as doubles.

`exact::kendall(x, y, side)` returns an `Outcome` with tau-b as the
statistic and both freedom fields infinite. It requires two to eight
untied rows. Under the null, all relative orderings must be equally
likely. Inserting the next largest rank after j earlier ranks adds j
concordances. The test keeps all n! scores, including equal scores.
`Less` counts scores at or below C and `Greater` counts scores at or
above C. `TwoSided` doubles the smaller inclusive probability, capped at 1.

Both functions reject unequal lengths (`LengthMismatch`), lengths over
their respective limits (`CountOverflow`), and NaN or infinity (`NonFinite`).
A zero denominator, including fewer than two rows or a constant column,
gives `Undefined`. For an otherwise defined coefficient any tie on either
axis gives `InvalidParameter` in the exact test. There is no automatic
switch to an approximation.

`ranks::kendall_test(x, y, side)` is that approximation, for more rows or
for ties. It judges C − D as normal with a mean of zero and the variance
under random relative orders. For n rows, let t be the size of each group
of equal values, and sum over the groups of either column.

```text
m = n (n - 1)
A = sum of t (t - 1)    B = sum of t (t - 1) (t - 2)    E = sum of t (t - 1) (2t + 5)
variance = (m (2n + 5) - Ex - Ey) / 18 + Ax Ay / (2m) + Bx By / (9m (n - 2))
```

There is no correction for steps, as in SciPy's `method="asymptotic"`. The
[tests](tests/kendall.rt) agree with it to 1e-11. Two rows work, with the last
term left out. The error rules are those of `kendall_tau_b`.

### Exact permutation test of two means

`exact::permutation_mean(a: &[f64], b: &[f64], side: Alternative)`
returns `Result<Outcome, Error>`. The statistic is mean(a) − mean(b).
Under the null every assignment of the pooled observations to the
original group sizes must be equally likely. This holds, for example,
under complete random assignment with no treatment effect on any unit.
Equal population means alone do not guarantee exchangeability.

For sizes n and m, each of the C(n + m, n) choices of positions for the
first group has equal weight. Repeated values retain their separate
positions. Each group uses `Moments` in pooled order (a followed by b).
Both permutation tests include ties within 100 times binary64 machine
epsilon times the absolute observed difference (about 2.22e-14 relative).
For the two-sided test this compares magnitudes. There is no absolute
tolerance at zero. This rule can group very close, distinct values together.
Enumeration is exhaustive, but rounding and cancellation can still affect
the comparison.

**Measurements in decimal units.** A large common offset can hide a tie.
The tolerance scales with the observed gap, not the original values.
For example, the two-sided p-value for `[37.0]` versus `[36.8, 36.8, 36.6]`
is 1/4 with these binary64 inputs. For `[100.9, 101.3]` versus `[101.7]`
it is 1/3. In exact decimal arithmetic the results are 2/4 and 2/3.
If your data are recorded in tenths, reading them as whole counts of tenths
(for example, 370 versus 368, 368 and 366) preserves those ties in these
examples. The returned statistic is then in tenths too. This limitation
also applies to `sampled_permutation_mean`.

- `Less` counts differences at or below the observed difference.
- `Greater` counts differences at or above it.
- `TwoSided` counts differences at least as large in absolute value.
  For unequal sample sizes this can differ from twice the smaller tail.

The p-value divides that count by the total number of assignments,
including the observed one. The two freedom fields are infinite.
An empty group returns `Undefined`. A combined size over 16 returns
`CountOverflow` before checking values. NaN or infinity gives `NonFinite`.
Errors from computing any mean propagate. A nonfinite difference in any
assignment gives `Overflow`.

The [tea-tasting example](examples/permutation_mean.rt) compares a binary
outcome with the corresponding one-sided Fisher test. For paired data,
use the sign-flip test below when its assumptions hold.

### Exact sign-flip test of a paired mean

Pass `exact::sign_flip_mean` a slice of 1 to 16 finite differences, all
taken in the same direction. Under the null, swapping the measurements
within any pair leaves the joint distribution unchanged. Each of the 2^n
sign assignments has equal weight. Zeros and repeated magnitudes are
allowed. Even a zero contributes two assignments and counts toward the cap.

The statistic is the original mean. `Less` counts means at or below it,
`Greater` counts means at or above it, and `TwoSided` counts means at least
as large in absolute value. The p-value is the count divided by the number
of assignments. All-zero input gives 1 for every alternative. Means use
`Moments` in input order, with comparisons on the rounded results.

An empty sample returns `Error::Undefined`. More than 16 observations
return `Error::CountOverflow` before checking values. A NaN or infinity
returns `Error::NonFinite`. Errors from computing any mean propagate.

The [layout example](examples/sign_flip.rt) includes both a tie and a zero.
Use `exact::wilcoxon` for inference on signed ranks when its stricter
input requirements hold.

### Sampled assignments

`exact::sampled_permutation_mean(a, b, rounds, side, &mut random)` and
`exact::sampled_sign_flip_mean(differences, rounds, side, &mut random)` are
the two tests above for samples of any size. They draw `rounds` random
assignments. The sampled permutation test uses the same relative tie
tolerance as the exhaustive permutation test. Sign flips are unchanged.

```text
p = (extreme assignments + 1) / (rounds + 1)
```

The added one is the observed assignment. It keeps the probability above
zero and the test valid for any number of rounds. With 9,999 rounds the
smallest possible p-value is 0.0001. Near p = 0.05 its standard error is
then about 0.002.

Labels are dealt one value at a time, in pooled order. A value joins the
first group with probability `places left / values left`, so every assignment
with the original sizes is as likely as the others, and the contract proves that
the sizes hold. Each sign takes one random bit. The same seed gives the same result.

Zero rounds give `InvalidResampleSize` before anything is drawn. An empty
sample gives `Undefined`. Other errors are those of the exact tests, without
their limit of 16. The [layout example](examples/sampled.rt) compares two
groups of 40 visitors.

### Exact Mann-Whitney test

`exact::mann_whitney` compares two independent samples. Under the null,
the labels are exchangeable. The test gives equal weight to each way of
assigning the pooled ranks to groups of the original sizes. At the limit
of 16 observations, two groups of eight give 12,870 assignments.

The statistic U counts wins for `a` over `b`. `Less` includes U values
at or below the observed count and `Greater` includes those at or above it.
`TwoSided` doubles the smaller probability and caps the result at 1.
See the [seedling example](examples/mann_whitney.rt).

| Input, checked in order | Error |
| --- | --- |
| Either sample empty | `Undefined` |
| More than 16 values in total | `CountOverflow` |
| Any NaN or infinity | `NonFinite` |
| Ties within or across groups, including opposite signed zeros | `InvalidParameter` |

### Exact signed-rank test

`exact::wilcoxon` takes a slice of independent paired differences. Under
the null, each sign is equally likely given the magnitudes. Rank absolute
differences from 1 for the smallest, then add the ranks of the positive
differences. The statistic is this sum for all three alternatives.
`Less` includes sums at or below the observed sum and `Greater` includes
sums at or above it. `TwoSided` doubles the smaller tail and caps it at 1.

The test enumerates all 2^n sign assignments, up to 65,536. Input checks
run in this order.

| Input | Error |
| --- | --- |
| Empty | `Undefined` |
| More than 16 differences | `CountOverflow` |
| Any NaN or infinity | `NonFinite` |
| Either signed zero or repeated absolute values | `InvalidParameter` |

The [route example](examples/wilcoxon.rt) shows a one-sided test.

`describe::normality_test(values)` is Jarque and Bera's, for large samples. `SignTest` counts wins
and losses with `push(x, y)` and `merge(other)`, and `p_value(side)` tests them.

### Shapiro–Wilk normality test

`normality::shapiro_wilk(values: &[f64])` returns
`Result<normality::ShapiroWilk, Error>`. Use independent, complete
observations. Choose the significance level before examining the data.
Small W indicates departure from normality.

```rust
let test = statistics::normality::shapiro_wilk(values)?;
let reject_at_five_percent = test.p < 0.05;
```

The function sorts a copy. Its `statistic` is the squared contrast of the
ordered observations with antisymmetric weights, divided by the sum of
squared deviations from the sample mean. It works in scaled units. Ties
stay in the sample, though coarse rounding affects the continuous null
calibration. The `p` field estimates the chance of a W this small or
smaller under a normal law.

| Sample size | Weights and calibration |
| --- | --- |
| 3 | Analytic W and exact null formula, subject to floating-point rounding |
| 4–11 | Approximate weights and a normal approximation to −ln(0.459n − 2.273 − ln(1 − W)) |
| 12–5000 | Approximate weights and a normal approximation to ln(1 − W) |

For n ≥ 4 the implementation uses [Royston's AS R94](https://doi.org/10.2307/2986146)
calibration with the [coefficients used by SciPy](https://github.com/scipy/scipy/blob/v1.15.3/scipy/stats/_ansari_swilk_statistics.pyx#L222-L233).
The normal scores use ranks (i − 3/8)/(n + 1/4). Correct the outermost
pair of weights and, from n = 6, the next pair. Rescale the remaining
weights so the squared norm is one. The p-value tends to 1 as W reaches
1. Very small probabilities can round to zero. The
[R manual](https://stat.ethz.ch/R-manual/R-patched/library/stats/html/shapiro.test.html)
notes that the approximation is intended for decisions at p below 0.1.

Fewer than three observations give `Undefined`, more than 5000 give
`CountOverflow`. Within range a NaN or infinity gives `NonFinite` and a
constant sample gives `Undefined`. A nonfinite squared contrast ratio or
approximate probability gives `Overflow`. The specifications cover the
ordered calculation and errors. [SciPy fixtures](tests/shapiro_reference.py)
check agreement separately, including two samples on either side of 5%.

### Anderson–Darling normality test

`normality::anderson_darling(values: &[f64])` returns
`Result<normality::AndersonDarling, Error>`. Use it on independent
observations when estimating both normal parameters from those observations.
Choose the significance level before examining the result.

```rust
let test = statistics::normality::anderson_darling(values)?;
let reject_at_five_percent = test.statistic > test.critical_5;
```

The function sorts a copy, estimates the mean and the standard deviation
with divisor n − 1, and returns the raw A² in `statistic`. For standardized
values z₁ ≤ … ≤ zₙ and standard normal CDF Φ, the
[NIST definition](https://www.itl.nist.gov/div898/handbook/eda/section3/eda35e.htm)
is A² = −n − Σᵢ (2i − 1) [ln Φ(zᵢ) + ln P(Z > zₙ₊₁₋ᵢ)] / n.
The implementation evaluates the smaller tail directly. The upper size
limit keeps |zᵢ| ≤ (n − 1)/√n < 32 in exact arithmetic, within the range of
the normal tail routine.

| Significance | 15% | 10% | 5% | 2.5% | 1% |
| --- | --- | --- | --- | --- | --- |
| Field | `critical_15` | `critical_10` | `critical_5` | `critical_2_5` | `critical_1` |
| Base value | 0.576 | 0.656 | 0.787 | 0.918 | 1.092 |

Each field divides the base value by 1 + 4/n − 25/n², following the
[Stephens calibration in SciPy 1.15.3](https://github.com/scipy/scipy/blob/v1.15.3/scipy/stats/_morestats.py#L2037-L2044)
without rounding to three decimals. These thresholds approximate the null
distribution. Ties are retained, but coarse rounding can change the false
positive rate. The test supplies no interpolated p-value.

The supported range is 20 through 1024 observations. Smaller samples give
`Undefined`, larger ones `CountOverflow`. Within range, a NaN or infinity
gives `NonFinite`, no spread gives `Undefined`, and a nonfinite statistic
gives `Overflow`. The contracts cover the sorted permutation, floating-point
calculation and errors. The [independent fixtures](tests/normality_reference.py)
check numerical agreement separately, including a pair of samples on
opposite sides of the 5% threshold.

### Multiple tests in `ranks`

Each function takes `&[f64]` and returns `Result<Vec<f64>, Error>`. Pass the raw
p-values of one family of tests. The output keeps the input order, including
ties. An empty input gives an empty vector. A NaN or infinity anywhere gives
`Error::NonFinite`. Otherwise a p-value outside [0, 1] gives `Error::InvalidProbability`.

For n tests, number the p-values from 1 to n in ascending order. Cap each
result at 1.

| Call | Adjustment at position i |
| --- | --- |
| `bonferroni(values)` | Multiply p by n. |
| `holm(values)` | Multiply each p by n − i + 1 and take the maximum through i. |
| `benjamini_hochberg(values)` | Multiply each p by n / i and take the minimum from i through n. |

Bonferroni takes linear time. The other two sort once and use binary searches
to restore the input order. See the [panel example](examples/multiple_tests.rt).

## Ranges: `intervals`

Each returns an `Interval` with `low` and `high`. The confidence is between 0 and 1.

| Call | Where this lies |
| --- | --- |
| `mean_interval(sample, confidence)` | The mean. |
| `difference_interval(a, b, confidence)` | The first mean less the second. |
| `variance_interval(sample, confidence)` | The variance of something normal. |
| `proportion_interval(successes, trials, confidence)` | A probability, by Wilson's method. |
| `exact_proportion_interval(successes, trials, confidence)` | The same by Clopper and Pearson's. |
| `correlation_interval(pairs, confidence)` | A correlation. |

`bootstrap(values, count, random)` returns the `Quantiles` of so many means of resamples.

### Bootstrap callbacks

All three functions in `intervals` return `Result<Quantiles, Error>`.
Each replicate draws as many rows as the input has, with replacement.
The statistic receives a slice of complete observations in draw order and
returns `Result<f64, Error>`. Its contract must accept any slice of that type.

| Call | Slice passed to the statistic | Input validation |
| --- | --- | --- |
| `bootstrap_by(values, count, random, score)` | `&[f64]` | Rejects NaN or infinity before the first draw, even when count is zero. |
| `paired_bootstrap(rows, count, random, score)` | `&[(f64, f64)]` | The statistic checks the supplied coordinates. |
| `bootstrap_rows(rows, count, random, score)` | `&[T]` where `T: Drop + Copy` | The statistic checks the supplied rows. |

Empty input returns `Error::Undefined`. For valid input, zero replicates
return empty quantiles without calling the statistic. Neither case advances
the generator. A callback error stops the run and propagates unchanged.
A NaN or infinite score returns `Error::NonFinite`. Both failures consume
the current replicate's draws and no further ones.

Use `central_interval(1, 40)` on the result for a 95% percentile interval.
See [median delivery times](examples/bootstrap_by.rt) and
[median travel time saved](examples/paired_bootstrap.rt).

## Random numbers

| Call | Result |
| --- | --- |
| `Random::new(seed)` | A generator. Not for secrets. |
| `next()` | 64 random bits. |
| `uniform()` | From 0 up to but not 1. |
| `below(limit)` | A whole number below `limit`, or 0 if `limit` is 0. |
| `normal()`, `exponential()` | With mean 0 and deviation 1, and with mean 1. |
| `permutation(count)` | All rows from 0 in a random order. |
| `choose(count, wanted)` | Different rows. |
| `resample(count)` | As many rows as there are, and some more than once. |

## Special functions

| Call | Result |
| --- | --- |
| `ln_gamma(x)` | The logarithm of the gamma function, for `x` above zero. |
| `erf(x)`, `erfc(x)` | The error function, and one less it. |
| `gamma_regularized(shape, x)` | Both parts, the lower one first. |
| `beta_regularized(a, b, x)` | Both parts, the lower one first. |

## Exact binomial sums

`Binomial::new(trials, probability)` has `pmf(k)`, `cdf(k)`, `at_least(k)` and `quantile(q)`.
It adds up weights, so it takes longer with more trials. `Counts::binomial` is faster.
