"""Vectorized SciPy reference for the experiment screen."""

import time

import numpy as np
import scipy
from scipy import stats

EXPERIMENTS, METRICS = 24, 192
VARIANT, CONTROL = 128, 96
ALPHA = 0.05
SEED = 7019


def describe():
    return {
        "peer": "SciPy",
        "scipy": scipy.__version__,
        "numpy": np.__version__,
        "experiments": EXPERIMENTS,
        "metrics": METRICS,
        "variant": VARIANT,
        "control": CONTROL,
        "seed": SEED,
        "test": "two-sided Welch",
        "adjustment": "Benjamini-Hochberg per experiment",
        "alpha": ALPHA,
    }


def setup():
    rng = np.random.default_rng(SEED)
    shape = (EXPERIMENTS, METRICS, 1)
    data = rng.standard_normal((EXPERIMENTS, METRICS, VARIANT + CONTROL))
    effect = rng.choice([-0.65, 0.0, 0.65], size=shape, p=[0.1, 0.8, 0.1])
    data[..., :VARIANT] *= rng.uniform(0.75, 1.5, size=shape)
    data[..., :VARIANT] += effect
    data.astype("<f8", copy=False).tofile("experiments.bin")


def _screen(data):
    tests = stats.ttest_ind(
        data[..., :VARIANT], data[..., VARIANT:],
        axis=-1, equal_var=False, alternative="two-sided",
    )
    q = stats.false_discovery_control(tests.pvalue, axis=-1, method="bh")
    return tests.statistic, tests.df, tests.pvalue, q, q <= ALPHA


def peer():
    data = np.fromfile("experiments.bin", dtype="<f8").reshape(
        EXPERIMENTS, METRICS, VARIANT + CONTROL
    )
    _screen(data)
    start = time.perf_counter_ns()
    result = _screen(data)
    return time.perf_counter_ns() - start, result


def check(lines, expected):
    if len(lines) != EXPERIMENTS * METRICS:
        raise ValueError(f"wrong number of metric rows: {len(lines)}")
    rows = [line.split() for line in lines]
    for index, row in enumerate(rows):
        if len(row) != 5 or row[-1] not in ("true", "false"):
            raise ValueError(f"malformed metric row {index}")
    observed = np.array([row[:-1] for row in rows], dtype=float)
    reference = np.column_stack([field.ravel() for field in expected[:-1]])
    for matrix in (observed, reference):
        if not np.isfinite(matrix).all():
            raise ValueError("non-finite test result")
        if np.any((matrix[:, 2:] < 0) | (matrix[:, 2:] > 1)):
            raise ValueError("invalid probability")
    matches = np.isclose(observed, reference, rtol=1e-9, atol=1e-14)
    if not matches.all():
        i, j = np.argwhere(~matches)[0]
        raise ValueError(f"metric {i}, column {j}: {observed[i,j]} vs {reference[i,j]}")
    decisions = np.array([row[-1] == "true" for row in rows])
    if not (np.array_equal(decisions, expected[-1].ravel())
            and np.array_equal(decisions, observed[:, 3] <= ALPHA)):
        raise ValueError("discovery decisions differ")
    return {"metrics": len(rows), "discoveries": int(decisions.sum())}
