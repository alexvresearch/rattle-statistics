"""Direct closed-form bivariate density on a grid, using Decimal arithmetic."""
from decimal import Decimal as D, getcontext

getcontext().prec = 65
pi = D("3.14159265358979323846264338327950288419716939937510582097494459231")
observations = [(0, 0), (1, -1), (1, -1), (2, 3), (-2, 1)]


def density(x, y):
    # H = [[2, 1], [1, 3]], det H = 5. Use the analytic inverse.
    total = D(0)
    for a, b in observations:
        u, v = x - a, y - b
        total += (-D(3*u*u - 2*u*v + 2*v*v)/10).exp()
    return total / (len(observations) * 2 * pi * D(5).sqrt())


for x in [-1, 0, 2]:
    print([float(density(x, y)) for y in [-2, 0, 3]])
