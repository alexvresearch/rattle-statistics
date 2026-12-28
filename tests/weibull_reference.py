"""Check the Weibull fixtures by Newton iteration on the raw profile likelihood."""
from decimal import Decimal, getcontext

getcontext().prec = 50


def estimates(values):
    x = list(map(Decimal, values))
    n = len(x)
    log_sum = sum(t.ln() for t in x)
    k = Decimal("0.5")
    for _ in range(45):
        weights = [t**k for t in x]
        mass = sum(weights)
        center = sum(t.ln() * w for t, w in zip(x, weights)) / mass
        score = 1 / k + log_sum / n - center
        if abs(score) < Decimal("1e-40"):
            break
        variance = sum((t.ln() - center) ** 2 * w for t, w in zip(x, weights)) / mass
        k += score / (1 / k**2 + variance)
    else:
        raise ArithmeticError("Newton iteration did not converge")
    scale = (mass / n) ** (1 / k)
    log_likelihood = n * k.ln() - n * k * scale.ln() + (k - 1) * log_sum - sum((t / scale) ** k for t in x)
    return k, scale, log_likelihood.exp()


for data in ([1, 2, 3, 4], [1, 1, 2, 2, 5, 10], [3, 5, 7, 18, 43, 85, 91, 98, 100, 130, 230, 487], [1, 2, 4]):
    print(*estimates(data))
