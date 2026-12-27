"""Writes tests/reference.rt: exact values to 50 digits, by sums that share nothing with the library.

    python3 tests/reference.py > tests/reference.rt
"""

from decimal import Decimal as D, getcontext

getcontext().prec = 130
getcontext().Emin, getcontext().Emax = -10**9, 10**9
PI = D("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117067982148086513282306647093844609550582231725359408128481")
BERNOULLI = [(1, 6), (-1, 30), (1, 42), (-1, 30), (5, 66), (-691, 2730), (7, 6), (-3617, 510),
             (43867, 798), (-174611, 330), (854513, 138), (-236364091, 2730), (8553103, 6)]


def ln_gamma(x):
    down = D(0)
    if x < 10000:
        product = D(1)
        while x < 10000:
            product *= x
            x += 1
        down = product.ln()
    total = (x - D("0.5")) * x.ln() - x + (2 * PI).ln() / 2 - down
    for k, (n, d) in enumerate(BERNOULLI, 1):
        total += D(n) / D(d) / (2 * k * (2 * k - 1)) / x ** (2 * k - 1)
    return total


def gamma_lower(a, x):
    """All parts are positive, so this sum loses nothing."""
    part = total = 1 / a
    n = a
    while part > total * D(10) ** -120:
        n += 1
        part *= x / n
        total += part
    return total * (a * x.ln() - x - ln_gamma(a)).exp()


def beta_lower(a, b, x):
    part = total = 1 / a
    n = D(0)
    while part > total * D(10) ** -120 * (1 - x):
        part *= x * (a + b + n) / (a + 1 + n)
        total += part
        n += 1
    return total * (a * x.ln() + b * (1 - x).ln() + ln_gamma(a + b) - ln_gamma(a) - ln_gamma(b)).exp()


def text(value):
    value = D(value)
    value = float(value) if value > D(10) ** -95 or value < -1 else 0.0  # Below that, the subtraction ran out of digits.
    return repr(value) if "." in repr(value) or "e" in repr(value) else repr(value) + ".0"


GAMMA = []
for a in [0.001, 0.1, 0.5, 1.0, 1.5, 3.25, 10.0, 25.5, 100.0, 1000.0, 12345.5]:
    spread = a ** 0.5
    for x in [a * 1e-6, a / 10, a - 2 * spread, a - spread / 3, a, a + spread / 2, a + 1, a + 3 * spread, a + 8 * spread, 4 * a + 20]:
        if x > 0:
            GAMMA.append((a, x))
BETA = []
for a, b in [(0.01, 0.5), (0.5, 0.5), (1.0, 1.0), (1.0, 7.0), (2.5, 0.75), (5.0, 3.0), (0.5, 40.0), (30.0, 45.5), (400.0, 3.0), (1000.0, 1500.0)]:
    for x in [1e-6, 0.001, 0.05, 0.2, 0.39, 0.5, 0.625, 0.8, 0.9375, 0.96875]:
        BETA.append((a, b, x))
GAMMAS = [1e-10, 0.01, 0.5, 1.5, 2.5, 7.0, 15.75, 16.0, 100.5, 12345.0, 1e10, 1e200]

print("//! Exact values, written by `reference.py`.\n")
print("/// Shape, x, the part below, the part above.")
print("pub const GAMMA: &[(f64, f64, f64, f64)] = &[")
for a, x in GAMMA:
    low = gamma_lower(D(a), D(x))
    print(f"    ({text(a)}, {text(x)}, {text(low)}, {text(1 - low)}),")
print("];\n\n/// Two shapes, x, the part below, the part above.")
print("pub const BETA: &[(f64, f64, f64, f64, f64)] = &[")
for a, b, x in BETA:
    low = beta_lower(D(a), D(b), D(x))
    high = beta_lower(D(b), D(a), 1 - D(x)) if x > 0.01 else 1 - low
    assert abs(low + high - 1) < D(10) ** -40
    print(f"    ({text(a)}, {text(b)}, {text(x)}, {text(low)}, {text(high)}),")
print("];\n\n/// x and the logarithm of the gamma function.")
print("pub const LN_GAMMA: &[(f64, f64)] = &[")
for x in GAMMAS:
    print(f"    ({text(x)}, {text(ln_gamma(D(x)))}),")
print("];")
