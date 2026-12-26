<p align="center"><img src="assets/moments.svg" width="90" alt=""></p>
<h1 align="center">Statistics for Rattle</h1>

<p align="center"><a href="examples/groups.rt">Grouped example</a> · <a href="#combine-sensor-batches-in-dataframe">DataFrame</a> · <a href="src/lib.rt">API</a> · <a href="specs/Lib.antt">Contracts</a> · <a href="tests/main.rt">Tests</a> · <a href="LICENSE">Apache 2.0</a></p>

Keep a running mean, variance and standard deviation for each group, then merge
the summaries to describe the whole sample. Each summary occupies fixed space.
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
import `statistics::Moments`.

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

Run `./run test` for numerical and boundary checks. Run `./run prove` for
the `//:statistics` AnTT contracts, or `./run check` for both and the example.
The contracts specify the ordered binary64 calculations and error branches.
They give no real-arithmetic error bound. The runner uses a pinned x86-64
Linux image by default.

## Next steps

Compare grouped results across merge orders on long series, then add covariance and correlation with the same error handling.
