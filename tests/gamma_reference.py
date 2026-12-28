"""Profile likelihood maximized directly in Decimal, without the score."""
from decimal import Decimal as D, getcontext
from math import prod

getcontext().prec = 68
HALF_LOG_TAU = D("0.91893853320467274178032973640561763986139747363778341281715154")


def log_gamma(k):
    # Translate to >=64 then apply Stirling through the inverse 17th power.
    x = k + 64
    coefficients = [(1, 12), (-1, 360), (1, 1260), (-1, 1680), (1, 1188),
                    (-691, 360360), (1, 156), (-3617, 122400), (43867, 244188)]
    series = sum(D(a) / b / x**(2*i+1) for i, (a, b) in enumerate(coefficients))
    return (x - D("0.5")) * x.ln() - x + HALF_LOG_TAU + series - prod(k + i for i in range(64)).ln()


def fit(data):
    xs = [D(x) for x in data]
    mean, logs = sum(xs) / len(xs), sum(x.ln() for x in xs)

    def likelihood(k):
        return (k - 1) * logs - len(xs) * (k + log_gamma(k) + k * (mean / k).ln())

    lo, hi = D(0), D(10)**9
    for _ in range(180):
        a, b = (2*lo + hi)/3, (lo + 2*hi)/3
        if likelihood(a) < likelihood(b):
            lo = a
        else:
            hi = b
    k = (lo + hi)/2
    print(float(k), float(mean/k), float(likelihood(k).exp()))


fit([1, 2, 3, 4])
fit([1, 1, 2, 2, 5, 10])
fit([3, 5, 7, 18, 43, 85, 91, 98, 100, 130, 230, 487])
fit([9999, 10000, 10001])
