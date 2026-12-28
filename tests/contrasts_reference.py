"""One-way regression with indicator columns and Student tails (NumPy, SciPy)."""
from itertools import combinations
import numpy as np
from scipy.stats import t


def report(*groups):
    x = np.repeat(np.eye(len(groups)), [len(g) for g in groups], axis=0)
    y = np.concatenate(groups)
    means, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    df = len(y) - rank
    mse = np.linalg.norm(y - x @ means)**2 / df
    contrasts = np.array([a - b for a, b in combinations(np.eye(rank), 2)])
    differences = contrasts @ means
    se = np.sqrt(np.diag(contrasts @ np.linalg.inv(x.T @ x) @ contrasts.T) * mse)
    ps = 2 * t.sf(abs(differences / se), df)
    order = np.argsort(ps)
    holm = np.empty_like(ps)
    holm[order] = np.minimum(1, np.maximum.accumulate(ps[order] * np.arange(len(ps), 0, -1)))
    half = t.isf(.025 / len(ps), df) * se
    print(df, mse)
    for row in zip(differences, se, ps, holm, differences - half, differences + half):
        print(*row)


report([1, 3], [2, 4, 6], [9])
report([4.17, 5.58, 5.18, 6.11, 4.5, 4.61, 5.17, 4.53, 5.33, 5.14],
       [4.81, 4.17, 4.41, 3.59, 5.87, 3.83, 6.03, 4.89, 4.32, 4.69],
       [6.31, 5.12, 5.54, 5.5, 5.37, 5.29, 4.92, 6.15, 5.8, 5.26])
