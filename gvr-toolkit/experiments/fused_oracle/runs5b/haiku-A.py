"""Standard-library numerical helpers. Only math is used."""

import math

_INF = math.inf
_LN2 = math.log(2.0)
_SQRT2 = math.sqrt(2.0)
_CF_TERMS = 100


def _exp(x):
    try:
        return math.exp(x)
    except OverflowError:
        return _INF


def _expm1(x):
    try:
        return math.expm1(x)
    except OverflowError:
        return _INF


def _agm(a, b):
    """Arithmetic-geometric mean of two non-negative floats (b > 0)."""
    for _ in range(200):
        a, b = 0.5 * (a + b), math.sqrt(a * b)
        if abs(a - b) <= 1e-16 * abs(a):
            break
    return 0.5 * (a + b)


def _scale_vec(v):
    """Divide a 3-vector by a power of two so its largest component is in [0.5, 1)."""
    m = max(abs(v[0]), abs(v[1]), abs(v[2]))
    if m == 0.0:
        return v
    _, e = math.frexp(m)
    return tuple(math.ldexp(c, -e) for c in v)


def log1p_(x):
    """log(1 + x)."""
    if x == -1.0:
        return -_INF
    return math.log1p(x)


def exprel(x):
    """(exp(x) - 1) / x, equal to 1 at x = 0."""
    if x == 0.0:
        return 1.0
    if x == _INF:
        return _INF
    if x > 709.0:
        # exp(x)/x = exp(x - log x) avoids overflow of exp(x) itself.
        return _exp(x - math.log(x))
    return math.expm1(x) / x


def versin_ratio(x):
    """(1 - cos x) / x**2 = (1/2) * (sin(x/2) / (x/2))**2, stable at all x."""
    if math.isinf(x):
        return 0.0
    h = 0.5 * x
    if h == 0.0:
        return 0.5
    s = math.sin(h) / h
    return 0.5 * s * s


def small_root(a, b, c):
    """Root of smaller magnitude of a*x**2 + b*x + c = 0 (real roots)."""
    a = float(a)
    b = float(b)
    c = float(c)
    if a == 0.0:
        if b == 0.0:
            raise ValueError("degenerate equation: a = b = 0")
        return (-c / b) + 0.0
    # Scale by a power of two (exact, leaves roots unchanged) to avoid overflow in b*b.
    m = max(abs(a), abs(b), abs(c))
    _, e = math.frexp(m)
    a = math.ldexp(a, -e)
    b = math.ldexp(b, -e)
    c = math.ldexp(c, -e)
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        raise ValueError("complex roots: negative discriminant")
    # Citardauq-style stable form: no cancellation in q.
    q = -0.5 * (b + math.copysign(math.sqrt(disc), b))
    if q == 0.0:
        return 0.0
    r2 = c / q
    if a == 0.0:  # a underflowed relative to b and c; the other root is huge
        return r2
    r1 = q / a
    return r1 if abs(r1) <= abs(r2) else r2


def hypot2(x, y):
    """sqrt(x**2 + y**2)."""
    return math.hypot(x, y)


def logaddexp(a, b):
    """log(exp(a) + exp(b)) without overflow or underflow."""
    m = max(a, b)
    if m == _INF or m == -_INF:
        return m
    return m + math.log1p(math.exp(-abs(a - b)))


def sigmoid(x):
    """1 / (1 + exp(-x)) evaluated without overflow."""
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def rel_kinetic(m, beta):
    """m * (1/sqrt(1 - beta**2) - 1), computed without cancellation at small beta."""
    if abs(beta) > 1.0:
        raise ValueError("|beta| must be <= 1")
    om = (1.0 - beta) * (1.0 + beta)  # 1 - beta**2 without cancellation
    if om == 0.0:
        if m == 0.0:
            return 0.0
        return _INF if m > 0.0 else -_INF
    g = 1.0 / math.sqrt(om)  # Lorentz factor
    # gamma - 1 = beta**2 * gamma**2 / (gamma + 1) = beta**2 / (om * (gamma + 1))
    return m * beta * beta / (om * (g + 1.0))


def gamma_eps(eps):
    """Lorentz factor 1/sqrt(1 - beta**2) with beta = 1 - eps."""
    if eps < 0.0 or eps > 2.0:
        raise ValueError("eps must lie in [0, 2]")
    om = eps * (2.0 - eps)  # equals 1 - beta**2 exactly
    if om == 0.0:
        return _INF
    return 1.0 / math.sqrt(om)


def pendulum_period(L, g, theta0):
    """Exact simple-pendulum period: 2*pi*sqrt(L/g) / AGM(1, cos(theta0/2)).

    Equivalent to 4*sqrt(L/g)*K(sin(theta0/2)) with K the complete elliptic integral.
    The amplitude is reduced to [0, pi] first, since the period depends only on that.
    """
    t = math.fmod(abs(theta0), 2.0 * math.pi)
    if t > math.pi:
        t = 2.0 * math.pi - t
    kp = abs(math.cos(0.5 * t))
    if kp == 0.0:
        return _INF
    return 2.0 * math.pi * math.sqrt(L / g) / _agm(1.0, kp)


def great_circle(R, lat1, lon1, lat2, lon2):
    """Great-circle distance on a sphere of radius R (haversine form, angles in radians)."""
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    s1 = math.sin(0.5 * dlat)
    s2 = math.sin(0.5 * dlon)
    h = s1 * s1 + math.cos(lat1) * math.cos(lat2) * s2 * s2
    h = min(1.0, max(0.0, h))
    return 2.0 * R * math.atan2(math.sqrt(h), math.sqrt(1.0 - h))


def vector_angle(ax, ay, az, bx, by, bz):
    """Angle in [0, pi] between nonzero 3-vectors, via atan2(|a x b|, a . b)."""
    a = _scale_vec((ax, ay, az))
    b = _scale_vec((bx, by, bz))
    if (a[0] == 0.0 and a[1] == 0.0 and a[2] == 0.0) or (
        b[0] == 0.0 and b[1] == 0.0 and b[2] == 0.0
    ):
        raise ValueError("zero-length vector")
    cx = a[1] * b[2] - a[2] * b[1]
    cy = a[2] * b[0] - a[0] * b[2]
    cz = a[0] * b[1] - a[1] * b[0]
    cross = math.hypot(cx, cy, cz)
    dot = a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    return math.atan2(cross, dot)


def triangle_area(a, b, c):
    """Triangle area from side lengths (Kahan's stable form of Heron's formula)."""
    if min(a, b, c) < 0.0:
        raise ValueError("side lengths must be non-negative")
    x, y, z = sorted((float(a), float(b), float(c)), reverse=True)
    if x == 0.0:
        return 0.0
    if x - (y + z) > 1e-12 * x:
        raise ValueError("side lengths violate the triangle inequality")
    # Scale by a power of two so the product cannot overflow or underflow.
    _, e = math.frexp(x)
    x = math.ldexp(x, -e)
    y = math.ldexp(y, -e)
    z = math.ldexp(z, -e)
    p = (x + (y + z)) * (z - (x - y)) * (z + (x - y)) * (x + (y - z))
    return math.ldexp(0.25 * math.sqrt(max(p, 0.0)), 2 * e)


def compound(P, r, n, t):
    """P * (1 + r/n)**(n*t), computed as P * exp(n*t*log1p(r/n))."""
    if P == 0.0:
        return 0.0
    return P * _exp(n * t * math.log1p(r / n))


def geom_sum(a, r, n):
    """Sum of a * r**k for k = 0..n-1, without cancellation near r = 1."""
    n = int(n)
    if n <= 0 or a == 0.0:
        return 0.0
    if r == 1.0:
        return a * float(n)
    if r == 0.0:
        return float(a)
    if r > 0.0:
        L = math.log(r)
        # (r**n - 1) / (r - 1)
        return a * _expm1(n * L) / math.expm1(L)
    # r < 0: r**n has sign (-1)**n
    L = math.log(-r)
    if n % 2 == 0:
        num = -_expm1(n * L)  # 1 - r**n
    else:
        num = 1.0 + _exp(n * L)  # 1 + |r|**n
    return a * num / (1.0 - r)


def midpoint(a, b):
    """(a + b) / 2 without spurious overflow."""
    s = a + b
    if math.isinf(s):
        return a / 2.0 + b / 2.0
    return s / 2.0


def normal_cdf(x):
    """Standard normal CDF."""
    return 0.5 * math.erfc(-x / _SQRT2)


def log_normal_cdf(x):
    """log of the standard normal CDF, accurate in both tails."""
    if x >= 0.0:
        # Phi(x) = 1 - Q, so log Phi = log1p(-Q) is accurate near 1.
        return math.log1p(-0.5 * math.erfc(x / _SQRT2))
    if x >= -5.0:
        return math.log(0.5 * math.erfc(-x / _SQRT2))
    # Far left tail: Phi(x) = phi(x) * R(t), t = -x, with the Mills ratio R
    # given by the Laplace continued fraction R = 1/(t + 1/(t + 2/(t + ...))).
    t = -x
    d = t
    for k in range(_CF_TERMS - 1, -1, -1):
        d = t + (k + 1) / d
    return -0.5 * t * t - 0.5 * math.log(2.0 * math.pi) - math.log(d)


def log_binom(n, k):
    """Natural log of C(n, k)."""
    if k < 0 or k > n:
        return -_INF
    k = min(k, n - k)
    if k == 0:
        return 0.0
    if k <= 10000:
        # C(n, k) = prod_{i=1..k} (1 + (n - k) / i); summing log1p terms avoids cancellation.
        m = n - k
        return math.fsum(math.log1p(m / i) for i in range(1, k + 1))
    # Large k: the result is large, so lgamma differences keep relative accuracy.
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def planck_x(x):
    """x**3 / (exp(x) - 1)."""
    if x == 0.0:
        return 0.0
    if x == _INF:
        return 0.0
    if x > 700.0:
        return math.exp(3.0 * math.log(x) - x)
    return (x * x) / exprel(x)


def sinc(x):
    """sin(x) / x, equal to 1 at x = 0."""
    if x == 0.0:
        return 1.0
    if math.isinf(x):
        return 0.0
    return math.sin(x) / x


def drag_time(m, g, k, f):
    """Time to reach fraction f of terminal speed under quadratic drag: sqrt(m/(g*k)) * atanh(f)."""
    return math.sqrt(m / g) / math.sqrt(k) * math.atanh(f)


def cbrt_real(x):
    """Real cube root (negative for negative x)."""
    if hasattr(math, "cbrt"):
        return math.cbrt(x)
    ax = abs(x)
    if ax == 0.0 or math.isinf(ax):
        return x
    y = ax ** (1.0 / 3.0)
    d = 3.0 * y * y
    if d > 0.0:  # one Newton step to refine the pow() result
        y = y - (y * y * y - ax) / d
    return math.copysign(y, x)


def log_sinh(x):
    """log(sinh(x)) for x > 0 (sinh(x) <= 0 otherwise)."""
    if x < 0.0:
        raise ValueError("log_sinh requires x >= 0")
    if x == 0.0:
        return -_INF
    # sinh x = e**x (1 - e**(-2x)) / 2
    return x - _LN2 + math.log(-math.expm1(-2.0 * x))


def softplus(x):
    """log(1 + exp(x)) without overflow or loss of precision."""
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    """Period 2*pi*sqrt(m/k) of a mass on a spring."""
    return 2.0 * math.pi * math.sqrt(m) / math.sqrt(k)


def projectile_range(v, theta, g):
    """Level-ground range v**2 * sin(2*theta) / g with no air resistance."""
    return v * v * math.sin(2.0 * theta) / g


def orbital_period(a, GM):
    """Orbital period 2*pi*sqrt(a**3 / GM) for semi-major axis a."""
    return 2.0 * math.pi * math.sqrt(a / GM) * a


def kinetic_energy(m, v):
    """Classical kinetic energy (1/2) * m * v**2."""
    return 0.5 * m * v * v
