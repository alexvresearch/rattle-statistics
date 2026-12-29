<p align="center"><img src="assets/moments.svg" width="90" alt=""></p>
<h1 align="center">Statistics for Rattle</h1>
<p align="center">Distributions, tests, intervals and random samples.</p>
<p align="center">
  <a href="https://github.com/alexvresearch/rattle-statistics/releases/latest"><img src="https://img.shields.io/github/v/release/alexvresearch/rattle-statistics" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/alexvresearch/rattle-statistics" alt="Apache License 2.0"></a>
</p>
<p align="center">
  <strong><a href="#quick-start">Quick start</a></strong> ·
  <a href="docs/README.md">Guide</a> ·
  <a href="API.md">API reference</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#contributing">Get help</a>
</p>

**rattle-statistics** answers questions about samples, in
[Rattle](https://github.com/anthropics/rattle).

- **15 continuous distributions on main (14 in 0.1.0) and 5 of counts**, with densities, both tails, quantiles and draws
- **Summaries** that you can merge: mean, variance, covariance, correlation and a fitted line
- **Tests**: t, F, chi-squared, analysis of variance, rank tests, Kolmogorov-Smirnov, and exact tests for counts
- **Intervals** for means, differences, variances, proportions and correlations, and a bootstrap
- **Shape**: quantiles, skewness, robust means, histograms and a smooth density
- **Random numbers** from a seed, the same on every machine

Every function has a [proved contract](CONTRIBUTING.md#proof-coverage) that names
the exact floating-point operations and their order. The tests also compare the
original distributions with exact values from 130-digit arithmetic. Densities and tails
are at most 3e-14 off there.

## Quick start

You need Docker with Linux x86-64 and AVX2. On Apple silicon it runs under
translation. You can also [use a compiler that you built](docs/install.md#use-a-compiler-that-you-built).

```sh
git clone --branch v0.1.0 https://github.com/alexvresearch/rattle-statistics.git
cd rattle-statistics
./run
```

The [example](examples/quickstart.rt) asks whether a new delivery route is
really faster, or whether ten good days were luck.

```rust
use statistics::describe::moments;
use statistics::hypothesis::welch_t_test;
use statistics::intervals::{difference_interval, mean_interval};
use statistics::{Alternative, Quantiles};

fn main() {
    // Minutes until a delivery arrives, by the old route and by the new one.
    let old = [31.0, 28.5, 35.0, 29.0, 40.5, 33.0, 30.5, 36.0, 32.0, 38.5];
    let new = [27.0, 25.5, 31.0, 24.0, 33.5, 28.0, 30.0, 26.5, 29.0, 27.5];
    for (name, times) in [("old", &old), ("new", &new)] {
        let sample = moments(times).unwrap();
        let range = mean_interval(&sample, 0.95).unwrap();
        println!(
            "{name}: mean {:.2}, middle {:.2}, the true mean is likely between {:.2} and {:.2}",
            sample.mean().unwrap().unwrap(), Quantiles::new(times).unwrap().median().unwrap().unwrap(), range.low, range.high,
        );
    }

    let (old, new) = (moments(&old).unwrap(), moments(&new).unwrap());
    let test = welch_t_test(&old, &new, Alternative::TwoSided).unwrap();
    let saved = difference_interval(&old, &new, 0.95).unwrap();
    println!("t = {:.3} with {:.1} degrees of freedom, p = {:.5}", test.statistic, test.freedom, test.p);
    println!("The new route saves between {:.2} and {:.2} minutes", saved.low, saved.high);
}
```

```text
old: mean 33.40, middle 32.50, the true mean is likely between 30.52 and 36.28
new: mean 28.20, middle 27.75, the true mean is likely between 26.21 and 30.19
t = 3.364 with 16.0 degrees of freedom, p = 0.00394
The new route saves between 1.92 and 8.48 minutes
```

[Add the library to a project](docs/install.md#import-the-bazel-library)

## Examples

| Program | What it shows |
| --- | --- |
| [contrasts.rt](examples/contrasts.rt) | Compare all pairs of plant treatments with Holm probabilities and simultaneous intervals (unreleased on main) |
| [planning.rt](examples/planning.rt) | Plants needed per arm for 90% power in a two-sided z test (unreleased on main) |
| [survey.rt](examples/survey.rt) | Which of two pages makes more visitors sign up |
| [waiting.rt](examples/waiting.rt) | How long a queue gets, by drawing 5,000 hours at random |
| [mann_whitney.rt](examples/mann_whitney.rt) | Exact comparison of two independent groups of seedlings (unreleased on main) |
| [gamma_fit.rt](examples/gamma_fit.rt) | Compare gamma and Weibull estimates for the same aircraft service intervals (unreleased on main) |
| [weibull_fit.rt](examples/weibull_fit.rt) | Estimate the chance of another 100 hours between aircraft equipment failures (unreleased on main) |
| [limits.rt](examples/limits.rt) | Weigh bags that passed a scale, follow the wind and size a flood wall (unreleased on main) |
| [triangular.rt](examples/triangular.rt) | Forecast repair time from two bounds and the most likely duration (unreleased on main) |
| [kendall.rt](examples/kendall.rt) | Measure agreement between judges with tied scores or test untied rankings exactly (unreleased on main) |
| [fisher_2x3.rt](examples/fisher_2x3.rt) | Compare damage rates across three shipping methods with fixed totals (unreleased on main) |
| [fisher_table.rt](examples/fisher_table.rt) | Compare three groups across three outcomes by counting tables with the same margins (unreleased on main) |
| [permutation_mean.rt](examples/permutation_mean.rt) | Compare milk-first guesses in Fisher’s tea-tasting experiment by enumerating 70 assignments (unreleased on main) |
| [sampled.rt](examples/sampled.rt) | Compare two groups of 40 visitors with 9,999 random assignments (unreleased on main) |
| [sign_flip.rt](examples/sign_flip.rt) | Exact test of mean time saved on paired tasks, including ties and zeros (unreleased on main) |
| [wilcoxon.rt](examples/wilcoxon.rt) | Exact signed-rank test of travel time savings (unreleased on main) |
| [panel.rt](examples/panel.rt) | Correlations by site with missing measurements and Holm-adjusted probabilities (unreleased on main) |
| [groups.rt](examples/groups.rt), [paired.rt](examples/paired.rt), [regression.rt](examples/regression.rt) | Summaries that are kept apart and merged later |
| [bootstrap_by.rt](examples/bootstrap_by.rt) | Bootstrap interval for the median delivery time (unreleased on main) |
| [paired_bootstrap.rt](examples/paired_bootstrap.rt) | Bootstrap interval for median minutes saved on matched routes (unreleased on main) |
| [quantiles.rt](examples/quantiles.rt), [bootstrap.rt](examples/bootstrap.rt) | Medians, percentiles, and an interval from resamples |
| [binomial.rt](examples/binomial.rt), [sign_test.rt](examples/sign_test.rt) | Exact chances of counts |
| [dataframe](examples/dataframe/main.rt) | Grouped means and intervals, plus covariance from nullable [DataFrame](https://github.com/alexvresearch/rattle-dataframe) columns on main |

Run one with `./run examples/survey.rt`. For the last one use
`examples/dataframe/run.sh ../rattle-dataframe` with a local checkout that supports
`RecordBatch` (tested with [d7c1932](https://github.com/alexvresearch/rattle-dataframe/tree/d7c19329ccd31ed8245e6e7c480b7e7377db3864)).

## Benchmarks

Times in **milliseconds** on one core. Lower is faster.

| Task | Rattle | NumPy |
| --- | ---: | ---: |
| Mean and variance of a million values | 6.6 | 1.1 |
| Sort a million and take the median | 24 | 19 |
| Ranks of a million | 175 | 126 |
| Histogram of a million in 100 bins | 4.0 | 5.2 |
| Draw a million normal numbers | 22 | 12 |
| 10,000 bootstrap means of 1,000 values | 90 | 107 |

The mean is slower because it also carries what each sum rounds away. These are
the best of several runs in Linux x86-64 Docker under Rosetta on an Apple M4 Pro.
[How to run the NumPy comparisons](benches/README.md)

For a comparison with SciPy, see the [A/B screening benchmark](benches/workload-tuning.md).
It tests 4,608 metrics across 24 experiments. Both implementations flagged
the same 962 results after correcting for multiple comparisons.

## Documentation

[Guide](docs/README.md) · [API reference](API.md) · [How summaries are calculated](docs/summaries.md) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md)

## Contributing

[Report a bug](https://github.com/alexvresearch/rattle-statistics/issues) or read the
[contribution guide](CONTRIBUTING.md) for local tests and proof checks.

## License

Copyright 2026 [alexvresearch](https://github.com/alexvresearch). Licensed under the
[Apache License 2.0](LICENSE).
