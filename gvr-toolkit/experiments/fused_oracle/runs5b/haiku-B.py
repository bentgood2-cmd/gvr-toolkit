"""Numerically careful elementary functions and physics helpers (standard library only)."""

import math

_INF = math.inf
_NAN = math.nan
_EPS = 2.220446049250313e-16
_SQRT2 = math.sqrt(2.0)
_LN2 = math.log(2.0)
_LN_2PI = math.log(2.0 * math.pi)


def _stirling_corr(m):
    """Stirling series correction S(m) with ln(m!) = (m+1/2)ln m - m + ln(2pi)/2 + S(m)."""
    m = float(m)
    m2 = m * m
    return (1.0 / m) * (1.0 / 12.0 - (1.0 / 360.0 - (1.0 / 1260.0 - 1.0 / (1680.0 * m2)) / m2) / m2)


def log1p_(x):
    """log(1 + x)."""
    x = float(x)
    if x == -1.0:
        return -_INF
    return math.log1p(x)


def exprel(x):
    """(exp(x) - 1) / x, equal to 1 at x = 0."""
    x = float(x)
    if x == 0.0:
        return 1.0
    if x > 700.0:
        if x == _INF:
            return _INF
        # exp(x)/x * (1 - exp(-x)); the exp(-x) term is negligible here
        return math.exp(x - math.log(x))
    return math.expm1(x) / x


def versin_ratio(x):
    """(1 - cos x) / x**2, equal to 1/2 at x = 0."""
    x = float(x)
    if math.isinf(x):
        return 0.0
    h = 0.5 * x
    if h == 0.0:
        return 0.5
    # 1 - cos x = 2 sin^2(x/2), so the ratio is (sin(h)/h)^2 / 2
    s = math.sin(h) / h
    return 0.5 * s * s


def small_root(a, b, c):
    """Root of smaller magnitude of a*x**2 + b*x + c = 0 (NaN if no real root)."""
    a = float(a)
    b = float(b)
    c = float(c)
    if a == 0.0:
        return _NAN if b == 0.0 else -c / b
    if c == 0.0:
        return 0.0
    m = max(abs(a), abs(b), abs(c))
    if math.isinf(m) or math.isnan(m):
        return _NAN
    # Power-of-two scaling is exact and avoids overflow/underflow in the discriminant.
    _, e = math.frexp(m)
    a = math.ldexp(a, -e)
    b = math.ldexp(b, -e)
    c = math.ldexp(c, -e)
    if a == 0.0:
        return _NAN if b == 0.0 else -c / b
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return _NAN
    # Citardauq form: avoid cancellation in the sum of roots.
    q = -0.5 * (b + math.copysign(math.sqrt(disc), b))
    if q == 0.0:
        return 0.0
    r1 = q / a
    r2 = c / q
    return r1 if abs(r1) <= abs(r2) else r2


def hypot2(x, y):
    """sqrt(x**2 + y**2)."""
    return math.hypot(float(x), float(y))


def logaddexp(a, b):
    """log(exp(a) + exp(b))."""
    a = float(a)
    b = float(b)
    if math.isnan(a) or math.isnan(b):
        return _NAN
    if a == -_INF:
        return b
    if b == -_INF:
        return a
    m = max(a, b)
    if m == _INF:
        return _INF
    return m + math.log1p(math.exp(-abs(a - b)))


def sigmoid(x):
    """1 / (1 + exp(-x)), evaluated without overflow for either sign of x."""
    x = float(x)
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def rel_kinetic(m, beta):
    """Relativistic kinetic energy divided by c**2: m*(1/sqrt(1 - beta**2) - 1)."""
    m = float(m)
    b = abs(float(beta))
    if b > 1.0:
        return _NAN
    if m == 0.0:
        return 0.0
    if b == 1.0:
        return m * _INF
    s = math.sqrt((1.0 - b) * (1.0 + b))
    # gamma - 1 = (1 - s)/s = b^2 / (s (1 + s)), which avoids cancellation at small beta
    gamma_minus_1 = b * b / (s * (1.0 + s))
    return m * gamma_minus_1


def gamma_eps(eps):
    """Lorentz factor 1/sqrt(1 - beta**2) with beta = 1 - eps."""
    eps = float(eps)
    if eps == 0.0 or eps == 2.0:
        return _INF
    if eps < 0.0 or eps > 2.0:
        return _NAN
    # 1 - beta^2 = eps * (2 - eps); the factored form avoids underflow of the product
    return 1.0 / (math.sqrt(eps) * math.sqrt(2.0 - eps))


def pendulum_period(L, g, theta0):
    """Exact period of a simple pendulum released from rest at amplitude theta0 (radians).

    T = 4 sqrt(L/g) K(k), k = sin(theta0/2), and K(k) = pi / (2 AGM(1, k')), k' = |cos(theta0/2)|.
    """
    L = float(L)
    g = float(g)
    th = float(theta0)
    kp = abs(math.cos(0.5 * th))
    if kp == 0.0:
        return _INF
    a, b = 1.0, kp
    for _ in range(200):
        a, b = 0.5 * (a + b), math.sqrt(a * b)
        if abs(a - b) <= 4.0 * _EPS * a:
            break
    agm = 0.5 * (a + b)
    return 2.0 * math.pi * math.sqrt(L / g) / agm


def great_circle(R, lat1, lon1, lat2, lon2):
    """Great-circle distance on a sphere of radius R (angles in radians).

    Uses the Vincenty form, which is well conditioned for all separations.
    """
    R = float(R)
    lat1 = float(lat1)
    lon1 = float(lon1)
    lat2 = float(lat2)
    lon2 = float(lon2)
    dl = lon2 - lon1
    s1, c1 = math.sin(lat1), math.cos(lat1)
    s2, c2 = math.sin(lat2), math.cos(lat2)
    sd, cd = math.sin(dl), math.cos(dl)
    x = c2 * sd
    y = c1 * s2 - s1 * c2 * cd
    num = math.hypot(x, y)
    den = s1 * s2 + c1 * c2 * cd
    return R * math.atan2(num, den)


def vector_angle(ax, ay, az, bx, by, bz):
    """Angle in [0, pi] between nonzero 3-vectors a and b, via atan2(|a x b|, a . b)."""

    def _scale(x, y, z):
        m = max(abs(x), abs(y), abs(z))
        if m == 0.0:
            return None
        _, e = math.frexp(m)
        return math.ldexp(x, -e), math.ldexp(y, -e), math.ldexp(z, -e)

    ua = _scale(float(ax), float(ay), float(az))
    ub = _scale(float(bx), float(by), float(bz))
    if ua is None or ub is None:
        return _NAN
    ux, uy, uz = ua
    vx, vy, vz = ub
    cx = uy * vz - uz * vy
    cy = uz * vx - ux * vz
    cz = ux * vy - uy * vx
    cross = math.hypot(cx, cy, cz)
    dot = ux * vx + uy * vy + uz * vz
    return math.atan2(cross, dot)


def triangle_area(a, b, c):
    """Area from side lengths using Kahan's stable form of Heron's formula (NaN if invalid)."""
    A, B, C = sorted((abs(float(a)), abs(float(b)), abs(float(c))), reverse=True)
    if math.isnan(A) or math.isnan(B) or math.isnan(C):
        return _NAN
    f2 = C - (A - B)
    if f2 < 0.0:
        if f2 < -4.0 * _EPS * A:
            return _NAN
        f2 = 0.0
    f1 = A + (B + C)
    f3 = C + (A - B)
    f4 = A + (B - C)
    return 0.25 * math.sqrt(f1) * math.sqrt(f2) * math.sqrt(f3) * math.sqrt(f4)


def compound(P, r, n, t):
    """P * (1 + r/n)**(n*t), computed as P * exp(n*t*log1p(r/n))."""
    P = float(P)
    r = float(r)
    n = float(n)
    t = float(t)
    if n == 0.0:
        return _NAN
    q = r / n
    if q < -1.0:
        return _NAN
    p = n * t
    if q == -1.0:
        if p == 0.0:
            return P
        if p > 0.0:
            return 0.0
        return math.copysign(_INF, P)
    x = p * math.log1p(q)
    try:
        g = math.exp(x)
    except OverflowError:
        g = _INF
    return P * g


def geom_sum(a, r, n):
    """Sum of a*r**k for k = 0 .. n-1, evaluated as a*(1 - r**n)/(1 - r) without cancellation."""
    a = float(a)
    r = float(r)
    n = int(n)
    if n <= 0 or a == 0.0:
        return 0.0
    if r == 0.0:
        return a
    if r == 1.0:
        return a * n
    if math.isnan(r):
        return _NAN
    R = abs(r)
    if math.isinf(R):
        return a * _INF / (1.0 - r) if n > 0 else 0.0
    if 0.5 <= R <= 2.0:
        L = math.log1p(R - 1.0)
    else:
        L = math.log(R)
    nL = n * L
    if r < 0.0 and n % 2 == 1:
        # r**n is negative: numerator 1 + |r|**n, no cancellation
        try:
            num = 1.0 + math.exp(nL)
        except OverflowError:
            num = _INF
    else:
        # numerator 1 - |r|**n = -expm1(n*L), accurate when |r| is near 1
        try:
            num = -math.expm1(nL)
        except OverflowError:
            num = -_INF
    return a * num / (1.0 - r)


def midpoint(a, b):
    """(a + b) / 2, written to avoid overflow of the intermediate sum."""
    return float(a) * 0.5 + float(b) * 0.5


def normal_cdf(x):
    """Standard normal CDF, Phi(x) = erfc(-x/sqrt(2)) / 2."""
    x = float(x)
    return 0.5 * math.erfc(-x / _SQRT2)


def log_normal_cdf(x):
    """log Phi(x), accurate in both tails."""
    x = float(x)
    if math.isnan(x):
        return _NAN
    if x == _INF:
        return 0.0
    if x == -_INF:
        return -_INF
    if x > 0.0:
        return math.log1p(-0.5 * math.erfc(x / _SQRT2))
    if x > -20.0:
        return math.log(0.5 * math.erfc(-x / _SQRT2))
    # Asymptotic Mills-ratio series: Phi(-t) = phi(t)/t * sum_k (-1)^k (2k-1)!! / t^(2k)
    t = -x
    t2 = t * t
    term = 1.0
    s = 1.0
    for k in range(1, 200):
        term *= -(2 * k - 1) / t2
        s += term
        if abs(term) < 1e-17 * abs(s):
            break
    return -0.5 * t2 - 0.5 * _LN_2PI - math.log(t) + math.log(s)


def log_binom(n, k):
    """Natural log of C(n, k); -inf when C(n, k) = 0."""
    n = int(n)
    k = int(k)
    if k < 0 or k > n:
        return -_INF
    k = min(k, n - k)
    if k == 0:
        return 0.0
    if k <= 1000:
        # All terms (n-k+i)/i are >= 2, so the sum of logs has no cancellation.
        return math.fsum(math.log((n - k + i) / i) for i in range(1, k + 1))
    # Large k (so n - k > 1000): Stirling form with the cancellation of linear terms done analytically.
    nk = n - k
    F = (k + 0.5) * math.log(n / k) + (nk + 0.5) * (-math.log1p(-k / n)) - 0.5 * math.log(n)
    return F + _stirling_corr(n) - _stirling_corr(k) - _stirling_corr(nk) - 0.5 * _LN_2PI


def planck_x(x):
    """x**3 / (exp(x) - 1)."""
    x = float(x)
    if x == 0.0:
        return 0.0
    if x > 700.0:
        e = math.exp(-x)
        if e == 0.0:
            return 0.0
        return x * x * x * e
    # x^3/(e^x - 1) = x^2 * (x/expm1(x)); the factored form survives tiny x
    return x * x * (x / math.expm1(x))


def sinc(x):
    """sin(x) / x, equal to 1 at x = 0."""
    x = float(x)
    if x == 0.0:
        return 1.0
    if math.isinf(x):
        return 0.0
    return math.sin(x) / x


def drag_time(m, g, k, f):
    """Time to reach fraction f of terminal speed under quadratic drag: sqrt(m/(g k)) * atanh(f)."""
    m = float(m)
    g = float(g)
    k = float(k)
    f = float(f)
    if f >= 1.0:
        return _INF
    return math.sqrt(m / g) / math.sqrt(k) * math.atanh(f)


def cbrt_real(x):
    """Real cube root of x (negative for negative x)."""
    x = float(x)
    if x == 0.0 or math.isinf(x) or math.isnan(x):
        return x
    if hasattr(math, "cbrt"):
        return math.cbrt(x)
    y = math.copysign(abs(x) ** (1.0 / 3.0), x)
    return y - (y * y * y - x) / (3.0 * y * y)


def log_sinh(x):
    """log(sinh(x)) for x > 0 (NaN for x < 0, -inf at 0)."""
    x = float(x)
    if math.isnan(x):
        return _NAN
    if x < 0.0:
        return _NAN
    if x == 0.0:
        return -_INF
    if x <= 1.0:
        return math.log(math.sinh(x))
    # sinh x = e^x (1 - e^(-2x)) / 2
    return x - _LN2 + math.log1p(-math.exp(-2.0 * x))


def softplus(x):
    """log(1 + exp(x)) without overflow."""
    x = float(x)
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    """Period of mass m on a spring of stiffness k: 2*pi*sqrt(m/k)."""
    return 2.0 * math.pi * math.sqrt(float(m) / float(k))


def projectile_range(v, theta, g):
    """Level-ground range without air resistance: v**2 * sin(2*theta) / g."""
    v = float(v)
    theta = float(theta)
    g = float(g)
    return (v * (v / g)) * math.sin(2.0 * theta)


def orbital_period(a, GM):
    """Orbital period 2*pi*sqrt(a**3/GM), written as 2*pi*a*sqrt(a/GM) to avoid overflow."""
    a = float(a)
    GM = float(GM)
    return 2.0 * math.pi * a * math.sqrt(a / GM)


def kinetic_energy(m, v):
    """Classical kinetic energy 1/2 * m * v**2 (multiplication order avoids spurious overflow)."""
    m = float(m)
    v = float(v)
    return 0.5 * m * v * v
