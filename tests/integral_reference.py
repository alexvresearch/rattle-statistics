"""Truncated normal and von Mises fixtures for tests/integrals.rt.

Everything is integrated with 50 digits, by the 20-point Gauss-Legendre rule
on 60 pieces, because SciPy approximates von Mises' distribution for a
concentration above 50. Only the standard library is needed.
"""
import math
from decimal import Decimal as D, getcontext

getcontext().prec = 50
PI = D("3.14159265358979323846264338327950288419716939937510582")


def rule(n):
    out = []
    for i in range(n // 2):
        x = D(repr(math.cos(math.pi * (i + 0.75) / (n + 0.5))))
        for _ in range(8):
            before, here = D(1), x
            for k in range(2, n + 1):
                before, here = here, ((2 * k - 1) * x * here - (k - 1) * before) / k
            slope = n * (x * here - before) / (x * x - 1)
            x -= here / slope
        out.append((x, 2 / ((1 - x * x) * slope * slope)))
    return out


RULE = rule(20)


def sums(density, a, b):
    """The integrals of the density, and of it times s and s squared."""
    total, half = [D(0)] * 3, (b - a) / 120
    for k in range(60):
        middle = a + half * (2 * k + 1)
        for x, w in RULE:
            for s in (middle - half * x, middle + half * x):
                mass = w * density(s) * half
                total = [total[0] + mass, total[1] + mass * s, total[2] + mass * s * s]
    return total


def sine(x):
    term = total = x
    n = 1
    while abs(term) > D("1e-48"):
        term = -term * x * x / ((n + 1) * (n + 2))
        n += 2
        total += term
    return total


def row(name, a, b, density, low, high, x):
    below, above = sums(density, low, x), sums(density, x, high)
    mass = below[0] + above[0]
    mean = (below[1] + above[1]) / mass
    variance = (below[2] + above[2]) / mass - mean * mean
    numbers = [mean, variance, density(x) / mass, below[0] / mass, above[0] / mass]
    print(f'    ("{name}", {a}, {b}, {float(x)!r}, {", ".join(repr(float(v)) for v in numbers)}),')


def kept(low, high, x):
    a, b = D(low), D(high)
    peak = max(a, -b, D(0)) if a > 0 or b < 0 else D(0)
    far = 260 / (peak + (peak * peak + 260).sqrt())
    a, b = (a, min(b, a + far)) if a > 0 else (max(a, b - far), b) if b < 0 else (max(a, -far), min(b, far))
    row("kept", float(low), float(high), lambda s: ((peak - s) * (peak + s) / 2).exp(), a, b, D(x))


def circle(k, x):
    k = D(k)
    far = min(PI, 18 / k.sqrt()) if k > 0 else PI
    row("circle", 0.0, float(k), lambda s: (-2 * k * sine(s / 2) ** 2).exp(), -far, far, D(x))


for low, high, x in [("-1e9", "1e9", 0.75), ("-1", "2", 0.5), ("0", "1e9", 3), ("3", "1e9", 3.25), ("30", "1e9", 30.0625),
                     ("-1e9", "-40", -40.03125), ("5", "5.0009765625", 5.00048828125), ("-8", "-7", -7.125), ("-20", "3", -3)]:
    kept(low, high, x)
for k, x in [(0, 1), (0.5, -2), (2, 0.25), (23, 1), (30, -0.5), (100, 0.125), (10000, -0.03125), (10000000, 0.001)]:
    circle(k, x)
