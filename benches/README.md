# Benchmarks

[Latest comparison · Beta probabilities in Welch tests](workload-tuning.md)

[Previous comparison · Welch tests across experiment panels](workload-followup.md)

[First change to moment collection](workload-optimization.md)

See the [A/B experiment screen against SciPy](workload.md) for a complete workflow.

## Individual operations

Times in milliseconds on one core. Lower is faster.

| Task | Rattle | NumPy |
| --- | ---: | ---: |
| Mean and variance of a million values | 6.6 | 1.1 |
| Skewness of a million | 9.2 | 2.7 |
| Sort a million and take the median | 24 | 19 |
| Ranks of a million | 175 | 126 |
| Histogram of a million in 100 bins | 4.0 | 5.2 |
| Draw a million normal numbers | 22 | 12 |
| Draw a million gamma numbers | 49 | 20 |
| 10,000 bootstrap means of 1,000 values | 90 | 107 |

| Task that NumPy doesn't have | Rattle |
| --- | ---: |
| 100,000 normal probabilities | 25 |
| 100,000 gamma probabilities | 26 |
| 100,000 Student probabilities | 50 |
| 10,000 normal quantiles | 19 |
| 10,000 gamma quantiles | 24 |
| Rank sum test with 100,000 values in each sample | 43 |
| Smooth density of 100,000 values at 100 places | 73 |

Each time is the best of 3 to 9 runs. NumPy 2.3.5 works on other random numbers of
the same distributions, so the printed results differ a little. Its ranks use
three sorts and share the places of equal values, like `scipy.stats.rankdata`.
These individual timings cover NumPy only on the Python side.

Both ran in Linux x86-64 Docker under Rosetta on an Apple M4 Pro, so expect other
ratios on an x86-64 machine. NumPy may gain more from native AVX2.

## Reproduce

```sh
./run benches/speed.rt
OPENBLAS_NUM_THREADS=1 python3 benches/numpy_speed.py
```
