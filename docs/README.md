# Guide

[Installation](install.md) · [API reference](../API.md) · [How summaries are calculated](summaries.md) · [Roadmap](../ROADMAP.md)

## Describe a sample

`describe::moments` reads a slice once and gives a `Moments`, with the count,
mean and variance. Keep one for each group and `merge` them later. For medians and
percentiles, `Quantiles` keeps a sorted copy.

```rust
let sample = moments(&minutes).unwrap();
let spread = sample.std_dev(1).unwrap();   // 1 for a sample, 0 for everyone there is
let slow = Quantiles::new(&minutes).unwrap().quantile(9, 10).unwrap();
```

A few wild values can pull a mean far away. `trimmed_mean` leaves out the ends,
and `median_deviation` measures the spread without them.

An `Option` is empty when there is no answer, like the mean of nothing. NaN and
infinity give `Error::NonFinite`.

## Work with a distribution

See [Distribution limits and cutoffs](distributions.md) for parameter ranges,
tail conventions, inverse searches and errors.

```rust
let height = Distribution::normal(170.0, 8.0).unwrap();
let tall = height.above(190.0);                 // 0.0062
let door = height.quantile(0.999).unwrap();     // 194.7
```

Use `above(x)` instead of `1.0 - below(x)`. It keeps its digits when it is tiny:
for a standard normal, `above(20.0)` is 2.75e-89. In the same way,
`quantile_above(1e-20)` works where `quantile(1.0 - 1e-20)` can't.

On main, try the [repair forecast](../examples/triangular.rt) when you
can specify bounds and a most likely value. With a minimum of two hours,
a peak at four and a maximum of ten, `Distribution::triangular(2., 4., 10.)`
puts the chance of exceeding seven hours at 18.75%. The 90th percentile
is about 7.81 hours. These probabilities depend on the assumed triangular
shape between the bounds.

Counts work alike, with `exactly`, `at_most` and `at_least`. All of them include
the count itself. `Binomial` is an older type that adds up weights one by one.
`Counts::binomial` is much faster when there are many trials.

On main, you can also [fit a distribution](../API.md#maximum-likelihood-fits-unreleased-on-main).
For independent waits of 0, 1 and 5 minutes, the estimated event rate is
three events in six minutes. The chance of waiting over two minutes is about 37%.

```rust
use statistics::fit;
let waits = fit::exponential(&[0.0, 1.0, 5.0]).unwrap();
let chance = waits.above(2.0);  // 0.367879
```

To fit complete lifetimes with a changing failure rate, use
[`fit::weibull`](../API.md#weibull-lifetimes-with-location-fixed-at-zero).
The [worked example](../examples/weibull_fit.rt) uses
[12 service intervals from Proschan's aircraft study](https://statwww.epfl.ch/davison/BMA/CUPsample.pdf#page=14).
The fitted probability that an interval exceeds 100 hours is about 35%.
The [gamma fit](../examples/gamma_fit.rt) on the same data gives shape
0.706 and scale 153 hours, putting the same probability near 37%.
Both fits assume all intervals ended in a failure. Ongoing intervals require
a method that accounts for censoring.

## Limits, angles and extremes (unreleased on main)

A bag filled to 500 g with a deviation of 6 g leaves the factory only if it
weighs at least 495 g. `Distribution::truncated_normal(500., 6., 495., f64::INFINITY)`
is the law of those that do. The [example](../examples/limits.rt) also uses
`Distribution::von_mises` for the direction of the wind and
`Distribution::gumbel` for the worst flood of a year.

## Plan a two-arm experiment (unreleased on main)

How many plants would a follow-up to
[PlantGrowth](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/PlantGrowth.html)
need to compare one treatment with a control? Suppose dried weights are
independent and normal, with known common variance 0.36. Choose a difference
of 0.5 to detect at a two-sided significance level of 5%. These are design
assumptions for the follow-up.

The [example](../examples/planning.rt) calls
`MeanTest::new(0.5, 0.36, 0.05)` and then `smallest(0.90, 50)`.
With 30 plants in each arm the z test has 89.75% power. With 31 it has
90.67%, so plan for 62 plants in total. Choose the sample size before
collecting data. This calculation assumes a single test at the planned size.

## Choose a test

A test asks how often luck alone gives a result at least as far out as yours.
That is `p`. A small one speaks against luck, but it isn't the chance that you are right.

| Question | Test |
| --- | --- |
| Is the mean different from a number? | `t_test` |
| Did the same subjects change? | `t_test` of the differences with 0, `signed_rank_test`, or `exact::wilcoxon` for small untied samples |
| Do two groups have different means? | `welch_t_test` |
| Does one group tend to have larger values? | `rank_sum_test`, or `exact::mann_whitney` for small untied samples |
| Do several groups differ? | `anova`, or `rank_anova` |
| Do two quantities rise together? | `correlation_test`, or `rank_correlation_test` |
| Do two samples come from the same distribution? | `same_distribution_test` |
| Does a sample come from this distribution? | `distribution_test` |
| Is a probability different from a number? | `binomial_test` |
| Do two groups succeed equally often? | `fisher_exact_test` |
| Do three groups have the same success rate? | [`exact::fisher_2x3`](../examples/fisher_2x3.rt) on unreleased main |
| Are the row and column labels associated in a small table with fixed margins? | [`exact::fisher_table`](../examples/fisher_table.rt) on unreleased main |
| Do the rows of a table of counts differ? | `independence_test` |
| Do counts fit what was expected? | `fit_test` |

The [shipping example](../examples/fisher_2x3.rt) uses one column per
shipping method. Pass the damaged counts `(5, 1, 0)` as the first row and
the intact counts `(0, 2, 4)` as the second. With these row and column
totals, 18 tables are possible. They have different probabilities. Of
924 ways to assign the six damaged labels, six give a table no more
likely than the observed one. The two-sided p-value is 6/924.

Run `./run examples/fisher_2x3.rt` from the project root. See the
[count limits](../API.md#fisher-test-for-two-rows-and-three-columns-unreleased-on-main)
before applying the test to larger groups.

For a 3 × 3 example run `./run examples/fisher_table.rt`. Each clinic has
two observations, all in the same outcome category. The test compares this
pattern with every table having the same row and column totals. See the
[search limits](../API.md#fisher-test-for-small-rectangular-tables-unreleased-on-main)
before choosing the test.

The t tests suppose that the means are close to normal, which holds for
large samples, or for small ones from a normal distribution. The rank tests
don't, but they need independent values too. The tests in `ranks` use approximations.

For [two judges ranking the same finalists](../examples/kendall.rt),
`ranks::kendall_tau_b` measures agreement even when places are shared.
The example also uses `exact::kendall` on two untied rankings of five finalists. The judges
agree on eight of ten pairs, giving tau-b = 0.6. Under independent random
rankings, 14 of the 120 possible relative orders show at least this much
agreement. This one-sided test requires untied data. Use `ranks::kendall_test`
for more than eight rows or for ties.

On main, [`exact::permutation_mean`](../examples/permutation_mean.rt) compares
two independent groups of up to 16 observations in total. Use it when
all assignments with those group sizes are equally likely under the null.
Equal means alone are insufficient. In the
[tea-tasting example from R](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/fisher.test.html),
the taster guessed milk first on three of four milk-first cups and one of
four tea-first cups. Of the 70 ways to label four cups as milk first, 17
give a difference at least as large as the observed 0.5.

On main, [`exact::sign_flip_mean`](../examples/sign_flip.rt) tests the mean
of up to 16 differences when either measurement in each pair could equally
have received the treatment. Keep tied differences and zeros in the sample.

For larger samples, [`exact::sampled_permutation_mean`](../examples/sampled.rt) and
`exact::sampled_sign_flip_mean` draw random assignments. Choose the number of
rounds before you look at the result, for example 9,999.

[`exact::mann_whitney`](../examples/mann_whitney.rt) enumerates
group assignments for two independent samples with up to 16 distinct values
in total. For paired samples, [`exact::wilcoxon`](../examples/wilcoxon.rt) enumerates signs
for up to 16 independent paired differences. It assumes symmetry about
zero under the null and requires nonzero differences of distinct magnitudes.

For `fit_test` and `independence_test`, expect five or more in each cell.

Choose the direction before you look. `Alternative::Greater` asks whether the
first is larger, and `TwoSided` takes both directions.

### Compare group means after ANOVA (unreleased on main)

The [PlantGrowth example](../examples/contrasts.rt) compares a control
and two treatments. For independent normal observations with equal
variance, `contrasts(&groups, 0.05)` pools the residual variation from
all three groups and gives simultaneous 95% Bonferroni intervals.
Use `holm_contrasts(&pairs)` on the complete family for adjusted p-values.

Treatment 1 averaged 0.865 less dried weight than treatment 2. The
interval for treatment 1 minus treatment 2 is [−1.577, −0.153], with
Holm p = 0.0134. Both comparisons against the control include zero
in their intervals.

### Several tests at once (unreleased on main)

Choose the family in advance. Include every raw p-value, even when only
one result looks interesting. Compare the adjusted values to the same
threshold you would use for one test.

- To limit the chance of even one false rejection, use `ranks::holm` or
  `ranks::bonferroni`. Both allow dependence among the tests.
- To limit the expected fraction of false discoveries among rejections,
  use `ranks::benjamini_hochberg` with independent tests.

The [panel example](../examples/multiple_tests.rt) compares all three
adjustments on the same binomial tests.

## Give a range

A 95% interval comes from a method that holds the true value in 95% of all
samples. It says more than a test: how large the effect may be.

```rust
let range = proportion_interval(74, 1000, 0.95).unwrap();   // 0.059 to 0.092
```

`exact_proportion_interval` never holds the value less often than it says, so it
is wider. For the mean of a sample that isn't normal, use a bootstrap.

```rust
let means = bootstrap(&minutes, 10_000, &mut Random::new(1)).unwrap();
let range = means.central_interval(1, 40).unwrap();         // 2.5% off each side
```

On main, use [`bootstrap_by`](../examples/bootstrap_by.rt) to estimate a
median instead. For matched measurements, [`paired_bootstrap`](../examples/paired_bootstrap.rt)
keeps both values together on every draw. Use `bootstrap_rows` for other
copyable records.

## Draw at random

`Random::new(seed)` gives the same numbers for the same seed on every machine.
Anyone who sees a few of them can work out the rest, so never use it for secrets.

```rust
let mut random = Random::new(7);
let waits = Distribution::exponential(0.2).unwrap().sample(1000, &mut random);
let winners = random.choose(entries.len(), 3).unwrap();     // three different rows
```

## Draw a smooth curve

`Smooth::new` puts a small normal curve on each value and adds them up. If there are
several humps, the width it chooses hides them. Try a smaller one with `with_width`.

## Where digits get lost

- `above` and `below` add up to one. The one that is close to one can't show how far it is.
- With a gamma or beta shape far below 1, the smaller of the two tails keeps
  fewer correct digits.
- The variance of a Weibull distribution loses digits when its shape is very large,
  because it subtracts two numbers that are almost the same.
- `random.below(limit)` prefers some numbers by at most `limit / 2^64`.
