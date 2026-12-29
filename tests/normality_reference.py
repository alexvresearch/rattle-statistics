"""Recompute the Anderson–Darling fixtures with Python's standard library.

Use the paired order statistics in NIST's definition and the fitted normal
critical values from SciPy 1.15.3 before rounding. See API.md for sources.
"""
from math import erfc, fsum, isclose, log, sqrt
from statistics import mean, stdev


def check(values, expected, five_percent):
    n = len(values)
    center, scale = mean(values), stdev(values)
    places = [(x - center) / scale for x in sorted(values)]
    terms = [(2*i - 1) * (log(erfc(-lo / sqrt(2)) / 2) + log(erfc(hi / sqrt(2)) / 2))
             for i, (lo, hi) in enumerate(zip(places, reversed(places)), 1)]
    statistic = -n - fsum(terms) / n
    # Rearrange the finite-sample adjustment to avoid sharing the evaluation order.
    critical = [c * n**2 / (n**2 + 4*n - 25) for c in (.576, .656, .787, .918, 1.092)]
    assert isclose(statistic, expected, rel_tol=0, abs_tol=2e-11)
    assert isclose(critical[2], five_percent, rel_tol=0, abs_tol=2e-15)
    print(n, statistic, critical)


check([7, 3, -4, 1, 2, -1, 6, 0, 1, -3, -1, 4, 2, 1, 3, -1, -2, 2, -5, 0],
      0.17358887924930144, 0.6918681318681319)
check([*range(30), 63], 0.7055860583328801, 0.7134971698113208)
check([*range(30), 64], 0.7424185724049295, 0.7134971698113208)
check([-1]*10 + [1]*10, 3.4312722970674585, 0.6918681318681319)
check([0]*1023 + [1], 395.26860468889913, 0.7839563614393049)
