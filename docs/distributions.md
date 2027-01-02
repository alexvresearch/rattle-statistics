# Distribution limits and cutoffs

Run `./run examples/cutoffs.rt` from the repository root. The [example](../examples/cutoffs.rt)
finds a normal threshold with upper probability `1e-20` and the smallest stock
that covers 95% of demand under a Poisson law with mean 4. Seven parts cover
about 94.89% of orders and eight cover 97.86%.

The example uses the [v0.1.0 API](https://github.com/alexvresearch/rattle-statistics/tree/df6f78923bb270592dfd53e42cbf41d0f355a1c5).
The four rows marked **0.2.0** require that version or later.

## Choose a continuous law

Call these constructors on `Distribution`. Locations, centers, modes and means
must be finite. Scales and deviations must be positive and finite. A **shape**
is a number in `(0, 1e9]`, including fractional values.

| Constructor | Additional checks | Range |
| --- | --- | --- |
| `normal(mean, deviation)` | | All real values |
| `log_normal(mean, deviation)` | Parameters describe the natural log | Positive values |
| `cauchy(center, scale)`, `laplace(center, scale)`, `logistic(center, scale)` | | All real values |
| `uniform(low, high)` | Positive finite width | [low, high] |
| `exponential(rate)` | Rate and reciprocal both positive and finite | [0, ∞) |
| `gamma(shape, scale)`, `weibull(shape, scale)` | Shape limit above | [0, ∞) |
| `pareto(shape, least)` | Shape limit above and positive finite least value | [least, ∞) |
| `beta(a, b)` | Both are shapes | [0, 1] |
| `student(freedom)` | Freedom is a shape | All real values |
| `chi_squared(freedom)`, `fisher(above, below)` | Each degree-of-freedom parameter is a shape | [0, ∞) |
| **0.2.0** `triangular(low, mode, high)` | Positive finite width, mode may equal either bound or lie between | [low, high] |
| **0.2.0** `gumbel(mode, scale)` | Models maxima | All real values |
| **0.2.0** `truncated_normal(mean, deviation, low, high)` | Ordered limits, finite nonempty search interval and positive finite scaled mass. Infinite limits allowed | [low, high] |
| **0.2.0** `von_mises(center, concentration)` | Nonnegative finite concentration. Zero gives a uniform angle | One turn from center − π to center + π in radians, without wrapping |

### Tails and inverses

`below(x)` gives P(X ≤ x) and `above(x)` gives P(X > x). For a standard normal,
`below(20)` rounds to 1 while `above(20)` is about 2.754 × 10⁻⁸⁹. Use
`quantile_above(p)` for a small upper probability. Forming `1 - p` first
can round to 1 and give an infinite cutoff.

Both inverses accept [0, 1]. At zero, `quantile` targets the lower endpoint
and `quantile_above` the upper. At one the roles reverse. For inputs above
0.5 each uses the opposite tail at the complementary probability.
The [search](../src/distribution.rt) operates before the final scale transform.

| Laws | Tail calculation | Inverse |
| --- | --- | --- |
| Normal and log-normal | Reflect a regularized gamma tail | Search the positive half and reflect |
| Student and Cauchy | Reflect a beta tail, with a power approximation beyond a standardized magnitude of `1e100` | Search the positive half and reflect |
| Gamma and chi-squared | Gamma series below shape + 1, continued fraction above | Search unless the gamma shape is 1, then use logarithms |
| Beta and Fisher | Beta continued fraction with arguments swapped for the opposite tail | Search. Fisher inverts its upper tail by swapping degrees of freedom and taking the reciprocal |
| Exponential, Weibull and Pareto | Transform to a unit exponential | Logarithms and the inverse scale transform |
| Uniform, triangular, logistic, Laplace and Gumbel | Direct formulas | Direct formulas |
| Truncated normal and von Mises | Integrate both sides and divide each by their sum | Search the lower tail and reflect for the upper |

The standard search uses up to 300 Newton and bisection steps between zero
and 1 for beta, or zero and positive infinity otherwise. The
[integrated laws](../src/integral.rt) use up to 200 steps within the support,
clipping the bracket where the log density falls by 800 from its peak.
The [gamma and beta iterations](../src/special.rt) allow 2,000,000 steps
per series or fraction. These limits bound work. Scaling can round endpoints,
and tiny probabilities can underflow.

## Choose a count law

`Counts` takes `u64` counts and floating-point probabilities. Both
`at_most(k)` and `at_least(k)` include k. For a strict upper tail use
`at_least(k + 1)` when the successor fits. For a single count use `exactly(k)`.

| Constructor | Accepted parameters | Count and tail calculation |
| --- | --- | --- |
| `Counts::binomial(n, p)` | n ≤ 1,000,000,000 and p in [0, 1] | Successes in n trials, beta tails |
| `Counts::poisson(mean)` | Mean in (0, 1e9] | Events, reversed gamma tails |
| `Counts::geometric(p)` | Same as negative binomial with r = 1 | Failures before the first success |
| `Counts::negative_binomial(r, p)` | r is a shape, p in (0, 1], computed mean r(1 − p)/p ≤ 1e9 | Failures before r successes for integer r, beta tails |
| `Counts::hypergeometric(n, marked, drawn)` | n ≤ 4,294,967,295 and neither count exceeds n | Marked items drawn without replacement. Sum outward from the cutoff on the side away from the mean, up to 2,000,000 steps |

[Counts](../src/counts.rt) accepts `quantile(q)` for 0 ≤ q < 1. It makes
40 binary decisions over 0 through 2⁴⁰ − 1, seeking the first k with
`at_most(k) >= q`. Zero returns 0 even when the first possible count is
positive. The search cannot return a count beyond its cap. Rounding near
a jump can change the cutoff.

[Binomial::new(n, p)](../src/lib.rt) accepts up to 4,294,967,295 trials
as `usize` and p in [0, 1]. It uses relative weights around the mode for
`pmf`, `cdf` and `at_least`. Its `quantile(q)` accepts **both** endpoints.
Zero returns 0. One returns n unless p is zero, when it returns 0.
The general search bisects [0, n], comparing the strict upper tail for
q above 0.5. For fair trials the median is n divided by two rounded down,
and through 53 trials the other interior cutoffs use integer sequence counts.

## Errors and numerical checks

| Input or operation | Result |
| --- | --- |
| Invalid `Distribution` or `Counts` constructor parameters | `Error::InvalidParameter` |
| Invalid inverse probability on either type, including NaN and infinity | `Error::InvalidProbability` |
| NaN passed to continuous density or tails | NaN |
| Nonfinite result for continuous mean or variance | `None` |
| `Binomial` probability outside [0, 1] | `Error::NonFinite` for NaN or infinity, otherwise `Error::InvalidProbability` |
| Too many `Binomial` trials | `Error::CountOverflow` after checking p |
| No continuous variance available for `deviation()` | `None` |
| Nonfinite result in checked binomial arithmetic | `Error::Overflow` |

The [continuous fixtures](../tests/distributions.rt) check density, both tails
and probability round trips at a relative tolerance of `1e-12`.
The [count fixtures](../tests/counts.rt) use `2e-12` for masses and tails
and check the count immediately before each positive cutoff. These tolerances
apply to the tested cases only.
