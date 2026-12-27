"""The tasks of speed.rt that NumPy has, on numbers with the same distribution."""

import time

import numpy as np

values = np.random.default_rng(1).normal(10.0, 3.0, 1_000_000)


def best(label, times, run):
    least = float("inf")
    for _ in range(times):
        start = time.perf_counter()
        total = run()
        least = min(least, time.perf_counter() - start)
    print(f"{label:<44} {least * 1000:9.2f} ms  {float(total):.9e}")


def skewness(x):
    place = (x - x.mean()) / x.std()
    return (place * place * place).mean()


def ranks(x):
    # The middle of the places of equal values, as scipy.stats.rankdata does it.
    order = np.argsort(x)
    sorted_values = x[order]
    first = np.concatenate(([True], sorted_values[1:] != sorted_values[:-1]))
    group = np.cumsum(first)[np.argsort(order)]
    ends = np.concatenate((np.nonzero(first)[0], [len(x)]))
    return 0.5 * (ends[group] + ends[group - 1] + 1)


def means(x, count):
    rng = np.random.default_rng(2)
    return np.sort([x[rng.integers(0, len(x), len(x))].mean() for _ in range(count)])


best("mean and variance of a million", 9, lambda: values.var(ddof=1) + 0 * values.mean())
best("skewness of a million", 9, lambda: skewness(values))
best("sort a million and take the median", 5, lambda: np.sort(values)[500_000])
best("ranks of a million", 5, lambda: ranks(values)[17])
best("histogram of a million in 100 bins", 9, lambda: np.histogram(values, 100, (0.0, 20.0))[0][50])
best("draw a million normal numbers", 5, lambda: np.random.default_rng(1).normal(10.0, 3.0, 1_000_000)[5])
best("draw a million gamma numbers", 5, lambda: np.random.default_rng(1).gamma(2.5, 1.0, 1_000_000)[5])
best("10,000 bootstrap means of 1,000", 3, lambda: means(values[:1000], 10_000)[5000])
