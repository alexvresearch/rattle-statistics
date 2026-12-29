"""Asymptotic Kendall fixtures for tests/kendall.rt from SciPy."""
from scipy.stats import kendalltau

ROWS = [
    ([1, 2, 2, 3, 4, 4, 4, 5, 6, 7, 8, 8], [2, 1, 3, 3, 5, 4, 5, 5, 9, 7, 7, 8]),
    ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [3, 1, 2, 10, 9, 4, 5, 8, 7, 6]),
    ([1, 1, 1, 2, 2, 2, 3, 3, 3], [5, 5, 1, 4, 4, 2, 0, 0, 0]),
]
for x, y in ROWS:
    for side in ("two-sided", "less", "greater"):
        got = kendalltau(x, y, method="asymptotic", alternative=side)
        print(repr(float(got.statistic)), repr(float(got.pvalue)))
