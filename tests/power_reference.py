"""Two-sided z-test power using Python's standard normal distribution."""
from math import sqrt
from statistics import NormalDist

normal = NormalDist()


def power(n, difference, variance, alpha):
    shift = abs(difference) * sqrt(n / (2 * variance))
    critical = normal.inv_cdf(1 - alpha / 2)
    return normal.cdf(shift - critical) + normal.cdf(-shift - critical)


for difference, variance, alpha, target in [(0.5, 1, 0.05, 0.8), (0.5, 0.36, 0.05, 0.9), (1, 1, 0.1, 0.8)]:
    for n in range(1, 501):
        if power(n, difference, variance, alpha) >= target:
            print(n, power(n - 1, difference, variance, alpha), power(n, difference, variance, alpha))
            break
print(power(1, 0.5, 1, 0.05))
