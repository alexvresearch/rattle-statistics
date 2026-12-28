"""Reference tied statistics and untied permutation tails from SciPy."""
from scipy.stats import kendalltau

for x, y in [
    ([1, 1, 2, 3, 4], [1, 1, 3, 2, 3]),
    ([0, 0, 1, 1, 2, 3], [1, 2, 3, 3, 4, 0]),
    ([1, 1, 2], [3, 2, 1]),
]:
    print(kendalltau(x, y, variant="b").statistic)

for y in [[1, 3, 2, 5, 4], [6, 2, 5, 1, 4, 3], [8, 7, 6, 5, 4, 3, 2, 1]]:
    for side in ["less", "greater", "two-sided"]:
        result = kendalltau(range(len(y)), y, method="exact", alternative=side)
        print(y, side, result.statistic, result.pvalue)
