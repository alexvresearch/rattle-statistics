<p align="center"><img src="assets/moments.svg" width="90" alt=""></p>
<h1 align="center">Statistics for Rattle</h1>

<p align="center"><a href="examples/groups.rt">Grouped example</a> · <a href="examples/paired.rt">Paired example</a> · <a href="#combine-sensor-batches-in-dataframe">DataFrame</a> · <a href="src/lib.rt">API</a> · <a href="specs/Lib.antt">Contracts</a> · <a href="tests/main.rt">Tests</a> · <a href="LICENSE">Apache 2.0</a></p>

Keep a running mean, variance and standard deviation for each group, then merge
the summaries to describe the whole sample. For matched readings, track
covariance and Pearson correlation as well. Each summary occupies fixed space.
You can discard observations as soon as you add them.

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
import `statistics::Moments` or `statistics::PairedMoments`.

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

Run `./run test` for numerical and boundary checks. Run `./run prove` for
the `//:statistics` AnTT contracts, or `./run check` for both and the two standalone examples.
The contracts specify the ordered binary64 calculations and error branches.
They give no real-arithmetic error bound. The runner uses a pinned x86-64
Linux image by default.

## Next steps

Compare grouped and paired results across merge orders on long series.
