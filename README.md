<p align="center"><img src="assets/moments.svg" width="90" alt=""></p>
<h1 align="center">Statistics for Rattle</h1>

<p align="center"><a href="examples/groups.rt">Grouped example</a> · <a href="examples/paired.rt">Paired example</a> · <a href="examples/regression.rt">Regression example</a> · <a href="examples/quantiles.rt">Quantiles example</a> · <a href="examples/bootstrap.rt">Bootstrap example</a> · <a href="examples/binomial.rt">Binomial example</a> · <a href="examples/sign_test.rt">Sign test</a> · <a href="#combine-sensor-batches-in-dataframe">DataFrame</a> · <a href="src/lib.rt">API</a> · <a href="specs/Lib.antt">Contracts</a> · <a href="tests/main.rt">Tests</a> · <a href="LICENSE">Apache 2.0</a></p>

Keep a running mean, variance and standard deviation for each group, then merge
the summaries to describe the whole sample. For matched readings, track
covariance and Pearson correlation or fit a least-squares line. These running
summaries occupy fixed space. For medians and percentiles, keep a sorted
copy of the sample with `Quantiles` and reuse it for each request. With
resampling indices you can also estimate a percentile bootstrap confidence
interval for the mean. For independent trials with a common success probability,
use `Binomial` to compute count probabilities, tails and discrete cutoffs.
Use `SignTest` to check whether one member of a matched pair tends to be larger.

## Try it

Run `./run example` from this checkout with Docker running. The [example](examples/groups.rt)
collects readings from two stations. Here is the same calculation with the
readings already grouped.

```rust
use statistics::Moments;

fn main() {
    let empty = Moments::new();
    let first = empty.push(10.0).unwrap().push(14.0).unwrap().push(12.0).unwrap();
    let second = empty.push(18.0).unwrap().push(22.0).unwrap();
    let pooled = first.merge(second).unwrap();
    assert_eq!(pooled.variance(1), Ok(Some(23.2)));
}
```

The combined sample variance is higher than either station's because it
includes the difference between the station means. Running the example gives the following output.

```text
north n=3 mean=12 sample variance=4
south n=2 mean=20 sample variance=8
all n=5 mean=15.2 sample variance=23.2
```

For a local Bazel dependency, add the following to your project's `MODULE.bazel`,
adjusting the relative path to the checkout.

```python
bazel_dep(name = "rattle_statistics")
local_path_override(module_name = "rattle_statistics", path = "../rattle-statistics")
```

Add `@rattle_statistics//:statistics` to the Rattle target's dependencies and
import `statistics::Moments`, `statistics::PairedMoments`, `statistics::Quantiles`,
`statistics::Binomial` or `statistics::{Alternative, SignTest}`.

## Working with samples

- Start with `Moments::new()`. Save the state returned by `push(x)` after each reading.
- Use `merge(other)` for disjoint samples. Empty summaries leave the other sample unchanged.
- Read `count()` and `mean()`. An empty sample has no mean.
- Pass `ddof = 0` to `variance` or `std_dev` for a population, or `1` for a sample.
  Both use a divisor of `count - ddof` and return `Ok(None)` when `count <= ddof`.

A non-finite reading returns `Error::NonFinite`. A combined count above
`usize::MAX` returns `Error::CountOverflow`. A non-finite answer returns
`Error::Overflow`. You can still ask for a standard deviation when the variance
overflows because the square root precedes the conversion back to the original units.

## Median and percentiles

On main, run `./run examples/quantiles.rt` to [summarize delivery times](examples/quantiles.rt).
Sort once and ask for the median and the 90th percentile in minutes.

```rust
use statistics::Quantiles;

fn main() {
    let minutes = [24.0, 8.0, 10.0, 12.0, 30.0, 14.0];
    let shift = Quantiles::new(&minutes).unwrap();
    assert_eq!(shift.median(), Ok(Some(13.0)));
    assert_eq!(shift.quantile(9, 10), Ok(Some(27.0)));
}
```

`Quantiles::new` copies the observations, rejects any NaN or infinity with
`Error::NonFinite` and sorts in ascending order with −0 before +0. It keeps
all duplicates. Construction uses O(n) space and O(n log n) comparisons.
Each query takes constant time.

`quantile(p, q)` takes a fraction of two `usize` values. A zero denominator
or `p > q` returns `Error::InvalidProbability`, even for an empty sample.
Valid requests on an empty sample return `Ok(None)`.

The method uses Hyndman–Fan type 7. In a sorted sample of size n, the
zero-based position is `(n - 1) * p / q`. An integral position returns that
observation unchanged, including the minimum at 0 and maximum at 1.
Between positions it interpolates linearly. Here the 90th percentile lies
at position 4.5, halfway between 24 and 30. `median()` asks for `1/2`.

The product, quotient and remainder use 128-bit integers. Equal neighbors
return the lower observation. Halfway cases use `f64::midpoint`. Otherwise
the calculation starts at the nearer endpoint or, across zero, adds two
weighted values to avoid overflowing the difference. Each weight uses its
own integer distance divided by the denominator after conversion to
binary64. Weights can round and opposite signs can cause cancellation.
A non-finite answer returns `Error::Overflow`.

## Percentile bootstrap for the mean

On main, run `./run examples/bootstrap.rt` to [estimate uncertainty in the
mean delivery time](examples/bootstrap.rt). The example enumerates all 27
ordered resamples of three deliveries. The mean is 32 minutes and the
nominal 95% percentile interval runs from 15.25 to 50.5 minutes.

For a smaller calculation, take two observations and enumerate the four
possible pairs of draws with replacement.

```rust
use statistics::Quantiles;

fn main() {
    let minutes = [18.0, 10.0];
    let rows: [&[usize]; 4] = [&[0, 0], &[1, 0], &[1, 1], &[0, 1]];
    let means = Quantiles::bootstrap_means(&minutes, &rows).unwrap();
    assert_eq!(means.central_interval(1, 4), Ok(Some((13.0, 15.0))));
}
```

Both mixed pairs contribute a mean of 14. The sorted means are 10, 14,
14 and 18. Taking a quarter off each tail gives a central 50% interval.
For larger samples, supply rows of independent uniform draws with replacement
from your own random source. The library makes no random draws. The
confidence level is nominal and coverage can be poor for small samples.

- `bootstrap_means` checks the entire original sample for non-finite values
  first, including observations absent from every row. It then processes
  rows in order. Each row must be nonempty and match the sample length
  (`Error::InvalidResampleSize`). Each zero-based index must be within the
  sample (`Error::InvalidResampleIndex`). The first error stops the calculation.
- Each row uses `Moments` in draw order and inherits its numerical guarantees
  and errors. For n observations and b rows, the calculation takes
  O(n + bn + b log b) time and O(b) extra space.
- `central_interval(tail, denominator)` queries any `Quantiles` at p and
  1 − p, where p is `tail / denominator`. Use `(1, 40)` for 95% or
  `(1, 20)` for 90%. Zero gives the full range and one half gives the
  median twice. A zero denominator or a tail above one half returns
  `Error::InvalidProbability`. No rows give an empty distribution, so
  valid queries return `Ok(None)`.

## Count successes in independent trials

On main, run `./run examples/binomial.rt` for a [blind tasting](examples/binomial.rt).
A taster picks the sweeter sample in 10 of 12 independent pairs. Under
random guessing, each choice has success probability one half. A one-sided
test for better performance counts all outcomes at least as good as 10.

```rust
use statistics::Binomial;

fn main() {
    let guessing = Binomial::new(12, 0.5).unwrap();
    let cutoff = guessing.quantile(0.95).unwrap();
    assert_eq!(cutoff, 9);
    let p_value = guessing.at_least(10).unwrap();
    assert!((p_value - 79.0 / 4096.0).abs() < 1.0e-15);
}
```

There are 66 sequences with 10 correct, 12 with 11 and one with 12.
Together they give a p-value of about 0.0193. At least 95% of random
guessers score nine or fewer. Ten is the first score beyond that cutoff.

- `Binomial::new(n, p)` accepts a `usize` trial count and a finite `f64`
  probability in [0, 1]. It checks for NaN and infinities (`Error::NonFinite`),
  then out-of-range probabilities (`Error::InvalidProbability`), then counts
  above `u32::MAX` (`Error::CountOverflow`).
- `pmf(k)` gives the probability of exactly k successes, `cdf(k)` gives at most
  k and `at_least(k)` gives at least k. Both tails include k. For `k > n`,
  they return 0, 1 and 0 respectively. Zero trials always give zero successes.
- Each probability query returns `Result<f64, Error>` and uses constant space. For a fair
  coin, exactly zero or exactly n successes has probability 2⁻ⁿ. These
  endpoint queries encode the power of two directly. Other queries sum
  weights outward from a mode in at most n steps. The trial limit bounds
  this work and keeps all counts and n + 1 exactly representable in binary64.
  The upper tail is summed directly, so it can remain positive when the
  lower cumulative probability has rounded to one.
- `quantile(q)` returns a `Result<usize, Error>` for the lowest count whose
  cumulative probability reaches `q`. It checks `q` like the constructor checks
  `p`. Zero always gives zero. One gives n unless p is zero, when it gives zero.
  For a fair coin, the median is n divided by two rounded down. Through 53 fair
  trials, counting sequences as integers preserves exact ties.
- Other cutoffs use a constant-space binary search with at most 32 tail queries.
  For `q <= 0.5` it advances past k when `cdf(k) < q`. Above one half, it
  advances when `at_least(k + 1) > 1 - q`. For an odd number of fair trials,
  the split at the median uses exactly one half. For a subnormal target the
  comparison uses scaled weights before division, retaining the direct power
  of two at the fair lower endpoint. The contract specifies these ordered
  computations. Near a jump, rounding can change the returned count.

The mode starts at weight 2⁵¹². Each side stops at the edge of the support
or before adding a weight below the smallest positive normal binary64 value.
The large scale keeps the cutoff well below even subnormal probabilities
after normalization. The final division cancels the scale. The calculation
can accumulate rounding error, tiny probabilities can round to zero and
a non-finite result returns `Error::Overflow`.

## Comparing matched deliveries

On main, run `./run examples/sign_test.rt` to compare [delivery times](examples/sign_test.rt).
The revised route is faster on seven deliveries, slower on one and unchanged
on one. With the original time first, a win means the revised route is faster.
Of the 256 equally likely sequences of eight signs under the null, eight have
seven wins and one has eight. The one-sided p-value is 9/256. Counting either
direction gives 18/256.

- Start with `SignTest::new()` and save the result of each `push(x, y)`.
  A win means `x > y`, a loss means `x < y` and an exact tie includes opposite
  signed zeros. Direct comparison also works for opposite finite extremes.
  A non-finite coordinate returns `Error::NonFinite`.
- Combine disjoint batches with `merge(other)`. Read `wins()`, `losses()` and
  `ties()` separately. Only wins and losses contribute to `sample_size()`.
  Both updates return `Error::CountOverflow` above `u32::MAX` non-ties or
  `usize::MAX` ties.
- Choose the alternative before inspecting the data. With independent pairs
  and an equal chance of either sign conditional on a non-tie, the win count
  follows `Binomial::new(sample_size, 0.5)`. The test ignores the magnitude
  of each difference. Ties can make this conditional question different
  from asking whether the median difference is zero.
- `p_value(Alternative::Greater)` counts at least the observed wins,
  `Alternative::Less` counts at most that many and `Alternative::TwoSided`
  counts outcomes at least as far from half the sample size in either
  direction. All include the observed outcome. Empty and all-tied summaries
  return `Ok(None)`.

The exact test uses the discrete binomial distribution, so attainable
p-values come in steps. For disjoint tails, the test uses symmetry to
count both tails before rounding the result. With 1,075 wins and no losses
the one-sided probability 2⁻¹⁰⁷⁵ is exactly halfway between zero and the
least positive binary64 value. It rounds to zero under ties-to-even.
The two-sided result 2⁻¹⁰⁷⁴ remains representable. The same binary64
rounding limits as `Binomial` apply. A non-finite calculation returns
`Error::Overflow`.

## Working with pairs

On main, run `./run examples/paired.rt` to [combine two shifts](examples/paired.rt)
and measure how service ratings vary with wait time. Each call to `push`
records one customer's wait in minutes and their rating.

```rust
use statistics::PairedMoments;

fn main() {
    let empty = PairedMoments::new();
    let morning = empty.push(1.0, 4.0).unwrap().push(2.0, 2.0).unwrap();
    let evening = empty.push(3.0, 3.0).unwrap().push(4.0, 1.0).unwrap();
    let day = morning.merge(evening).unwrap();
    assert_eq!(day.covariance(0), Ok(Some(-1.0)));
    assert_eq!(day.covariance(1), Ok(Some(-4.0 / 3.0)));
    assert_eq!(day.correlation(), Ok(Some(-0.8)));
}
```

- `count()` counts complete pairs. A non-finite value in either coordinate
  rejects the pair with `Error::NonFinite`.
- `x()` and `y()` return the individual `Moments` summaries. For these
  customers, `day.x().mean()` gives the mean wait of 2.5 minutes.
- `covariance(ddof)` uses the same divisor and empty-result rule as `variance`.
  Pass 0 for population covariance or 1 for sample covariance.
- `correlation()` returns `Ok(None)` for fewer than two pairs or a constant
  coordinate. Otherwise it returns Pearson's r, clamping rounding excursions
  to the interval [−1, 1]. Here the negative sign means that longer waits
  tended to coincide with lower ratings.

## Estimate delivery time

On main, run `./run examples/regression.rt` to [fit a line](examples/regression.rt)
after merging two shifts. The first coordinate is distance in kilometers and
the second is elapsed time in minutes. Each delivery has equal weight.

```rust
use statistics::PairedMoments;

fn main() {
    let empty = PairedMoments::new();
    let morning = empty.push(2.0, 9.0).unwrap().push(4.0, 15.0).unwrap();
    let afternoon = empty.push(6.0, 18.0).unwrap();
    let day = morning.merge(afternoon).unwrap();
    let line = day.linear_fit().unwrap().unwrap();
    assert_eq!(line.slope(), Ok(2.25));
    assert_eq!(line.intercept(), Ok(5.0));
    assert_eq!(line.predict(5.0), Ok(16.25));
}
```

The fitted time rises by 2.25 minutes per kilometer. The line crosses the
time axis at 5 minutes and gives an estimate of 16.25 minutes for 5 km.

- `linear_fit()` fits y on x with an intercept. It returns `Ok(None)` for
  fewer than two pairs or zero spread in x. Constant y with varying x
  gives a horizontal line.
- A `LinearFit` is a snapshot. Call `linear_fit()` again after adding more pairs.
  `slope()`, `intercept()` and `predict(x)` return `Result<f64, Error>`.
  A coefficient can overflow while predictions inside the sample remain finite.
- A non-finite prediction input returns `Error::NonFinite`. A non-finite
  scaled slope during fitting or a non-finite output returns `Error::Overflow`.

## Combine sensor batches in DataFrame

The [sensor example](examples/dataframe/main.rt) groups rows by name
and combines two summaries for each sensor. The three indoor readings
have mean 22 and sample variance 13. The two outside readings have mean
−1 and sample variance 18. This works even though one batch contains
just a single reading for each sensor.

```sh
./examples/dataframe/run.sh ../rattle-dataframe
```

Pass the path to a local [DataFrame checkout](https://github.com/alexvresearch/rattle-dataframe/tree/c164179bcbc6dc7d1c728339dd7c07ad260cbd65).
The example uses the Rattle toolchain selected by that checkout.

## Numerical guarantees

The [pairwise update](https://www.osti.gov/servlets/purl/1028931/) combines
centered sums of squares in a shared power-of-two scale. It tracks small
deviations relative to a group origin and carries the rounding residual of
each combined sum into the mean. Different merge orders can round differently.
Extreme changes of scale can underflow, and counts above 2⁵³ may round when
converted to floating point.

For pairs, each coordinate has its own power-of-two scale. A merge adds
the centered products within each batch and a correction for the differences
between batch means. Covariance restores both units. They cancel in Pearson's
r, so correlation can stay finite even if covariance overflows.

The fit divides the scaled sum of centered products by the scaled sum of
squared deviations in x. This avoids forming a variance or covariance in
the original units. Prediction uses the two means and the scaled slope.
For nearby observations it also carries a correction from the mean offsets.
Prediction tries the original units when the scaled estimate is non-finite
or the scaled query is subnormal or zero. A very small slope can round to
zero in the original units even while the scaled line gives different
predictions. Rounding, cancellation and underflow can still affect the
result, especially far from the observed range.

Run `./run test` for numerical and boundary checks. Run `./run prove` for
the `//:statistics` AnTT contracts, or `./run check` for both and the seven
standalone examples. The contracts specify the ordered binary64 calculations
and error branches.
They give no real-arithmetic error bound. The runner uses a pinned x86-64
Linux image by default.

## Comparing merge orders on long series

Run `./run test` to reproduce the [long series checks](tests/main.rt) on main.
They feed 32,639 readings to `Moments` and `PairedMoments` one at a time and
in 128 batches. The first 127 batches have 256 readings each and the last
has 127. The tests merge batches in forward order, in reverse order and by
repeatedly merging adjacent pairs into a balanced tree.

The reference uses every combination of integers i from 0 to 256 and j
from 0 to 126. Their population variances are 5,504 and 1,344 and their
covariance is zero. For x = i + j and y = 3j − 2i, the means are 191 and
−67 and the population covariance is 3 × 1,344 − 2 × 5,504 = −6,976.
The tests also shift the readings near 2⁵³ and −2⁵², scale the axes by
2⁴⁸⁰ and 2⁻⁴⁸⁰, and use y = 86j − 21i to make the covariance zero.

Each order must recover the exact counts and means for these inputs.
The relative tolerance for nonzero variances, standard deviations,
covariances and correlations is 10⁻¹⁴. For zero correlation the absolute
tolerance is 10⁻¹⁴. For zero covariance multiply that tolerance by the
product of the reference standard deviations. These thresholds apply
only to these series. Fix the batch boundaries and merge order when
you need reproducible rounding.
