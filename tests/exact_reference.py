"""Exact answers for the tests of counts, by adding fractions. Prints rows for tests/hypotheses.rt."""
from fractions import Fraction as F
from math import comb


def binomial(n, p):
    return [comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]


def hypergeometric(a, b, c, d):
    n, row, column = a + b + c + d, a + b, a + c
    return [F(comb(column, k) * comb(n - column, row - k), comb(n, row)) if k <= row else F(0) for k in range(column + 1)]


def answers(law, seen):
    both = min(F(1), sum(m for m in law if m <= law[seen]))
    return float(both), float(sum(law[seen:])), float(sum(law[: seen + 1]))


for seen, n, p in [(3, 15, F(1, 8)), (40, 100, F(1, 2)), (2, 60, F(1, 4)), (0, 9, F(1, 2)), (9, 9, F(1, 2)), (600, 1000, F(1, 2)), (13, 100, F(1, 16)), (5, 10, F(1, 2))]:
    print(f"BINOMIAL ({seen}, {n}, {float(p)}, {answers(binomial(n, p), seen)}),")
for a, b, c, d in [(6, 2, 1, 4), (8, 2, 1, 5), (1, 9, 11, 3), (0, 5, 5, 0), (120, 80, 90, 110), (3, 3, 3, 3), (30, 200, 5, 100)]:
    print(f"FISHER (({a}, {b}), ({c}, {d}), {answers(hypergeometric(a, b, c, d), a)}),")
