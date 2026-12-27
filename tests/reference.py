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
    value = float(value) if abs(value) > D(10) ** -95 else 0.0  # Below that, the subtraction ran out of digits.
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

HALF = D("0.5")


def both(low, high=None):
    return (low, 1 - low if high is None else high)


def beta_both(a, b, x):
    """The side whose own sum is quick, and the other as its complement."""
    if x < HALF:
        return both(beta_lower(a, b, x))
    high = beta_lower(b, a, 1 - x)
    return both(1 - high, high)


def beta_height(a, b, x):
    return ((a - 1) * x.ln() + (b - 1) * (1 - x).ln() + ln_gamma(a + b) - ln_gamma(a) - ln_gamma(b)).exp()


def gamma_height(a, x):
    return ((a - 1) * x.ln() - x - ln_gamma(a)).exp()


def standard(name, a, b, z):
    """The density, the part below and the part above, at a place of the standard shape."""
    if name == "normal":
        low, high = both(gamma_lower(HALF, z * z / 2)) if z else (D(0), D(1))
        parts = (HALF + low / 2, high / 2) if z >= 0 else (high / 2, HALF + low / 2)
        return ((-z * z / 2).exp() / (2 * PI).sqrt(), *parts)
    if name == "gamma":
        return (gamma_height(a, z), *both(gamma_lower(a, z)))
    if name == "beta":
        return (beta_height(a, b, z), *beta_both(a, b, z))
    if name == "student":
        height = (ln_gamma((a + 1) / 2) - ln_gamma(a / 2) - (a + 1) / 2 * (1 + z * z / a).ln()).exp() / (a * PI).sqrt()
        tail = beta_both(a / 2, HALF, a / (a + z * z))[0] / 2
        return (height, tail, 1 - tail) if z < 0 else (height, 1 - tail, tail)
    if name == "fisher":
        p = a * z / (a * z + b)
        return (beta_height(a / 2, b / 2, p) * p * (1 - p) / z, *beta_both(a / 2, b / 2, p))
    if name == "logistic":
        e = (-z).exp()
        return (e / (1 + e) ** 2, 1 / (1 + e), e / (1 + e))
    if name == "laplace":
        e = (-abs(z)).exp() / 2
        return (e, 1 - e, e) if z > 0 else (e, e, 1 - e)
    raise ValueError(name)


def law(name, a, b, x):
    a, b, x = D(a), D(b), D(x)
    if name in ("normal", "logistic", "laplace"):
        d, low, high = standard(name, a, b, (x - a) / b)
        return d / b, low, high
    if name == "cauchy":
        d, low, high = standard("student", D(1), b, (x - a) / b)
        return d / b, low, high
    if name == "log_normal":
        d, low, high = standard("normal", a, b, (x.ln() - a) / b)
        return d / b / x, low, high
    if name == "gamma":
        d, low, high = standard("gamma", a, b, x / b)
        return d / b, low, high
    if name == "chi_squared":
        d, low, high = standard("gamma", a / 2, b, x / 2)
        return d / 2, low, high
    if name == "exponential":
        return a * (-a * x).exp(), 1 - (-a * x).exp(), (-a * x).exp()
    if name == "weibull":
        z = (a * (x / b).ln()).exp()
        return a * z / x * (-z).exp(), 1 - (-z).exp(), (-z).exp()
    if name == "pareto":
        high = (a * (b / x).ln()).exp()
        return a * high / x, 1 - high, high
    if name == "uniform":
        return 1 / (b - a), (x - a) / (b - a), (b - x) / (b - a)
    return standard(name, a, b, x)


LAWS = [("normal", 3.0, 2.0, [-36.0, -3.5, 1.0, 3.0, 3.25, 9.0, 40.0]),
        ("log_normal", 0.5, 0.75, [0.001, 0.5, 1.5, 10.0, 1000.0]),
        ("uniform", -1.0, 4.0, [-0.75, 1.5, 3.9375]),
        ("exponential", 0.25, 0.0, [1e-9, 0.5, 4.0, 100.0]),
        ("gamma", 2.5, 3.0, [0.001, 1.0, 7.5, 20.0, 200.0]), ("gamma", 0.125, 1.0, [1e-12, 0.01, 1.0, 9.0]), ("gamma", 5000.0, 0.5, [2300.0, 2500.0, 2650.0]),
        ("chi_squared", 1.0, 0.0, [0.0001, 3.84, 60.0]), ("chi_squared", 2.0, 0.0, [0.5, 5.99]), ("chi_squared", 47.0, 0.0, [20.0, 47.0, 90.0]),
        ("beta", 0.5, 0.5, [1e-10, 0.25, 0.875]), ("beta", 2.0, 5.5, [0.001, 0.3, 0.75, 0.99]), ("beta", 300.0, 800.0, [0.22, 0.27, 0.35]),
        ("student", 1.0, 0.0, [-1000.0, 0.5, 40.0]), ("student", 3.5, 0.0, [-20.0, -1.0, 0.001, 2.0, 100.0]), ("student", 5000.0, 0.0, [-6.0, 0.25, 2.0]),
        ("fisher", 3.0, 10.0, [0.01, 1.0, 3.7, 50.0]), ("fisher", 1.0, 1.0, [0.0001, 160.0]), ("fisher", 200.0, 350.0, [0.7, 1.0, 1.5]),
        ("weibull", 1.5, 2.0, [0.01, 1.7, 9.0]), ("weibull", 0.5, 1.0, [0.001, 1.0, 400.0]),
        ("pareto", 2.5, 2.0, [2.5, 10.0, 1e6]), ("cauchy", 1.0, 2.0, [-50.0, 1.5, 1e5]),
        ("logistic", 1.0, 2.0, [-40.0, 0.5, 30.0]), ("laplace", 1.0, 2.0, [-40.0, 0.5, 30.0])]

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
print("\n/// A distribution and its two numbers, x, the density, the part below, the part above.")
print("pub const LAWS: &[(&str, f64, f64, f64, f64, f64, f64)] = &[")
for name, a, b, places in LAWS:
    for x in places:
        d, low, high = law(name, a, b, x)
        print(f'    ("{name}", {text(a)}, {text(b)}, {text(x)}, {text(d)}, {text(low)}, {text(high)}),')
print("];")
