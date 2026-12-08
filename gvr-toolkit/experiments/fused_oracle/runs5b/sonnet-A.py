import math
from fractions import Fraction

_INF = math.inf
_NAN = math.nan
_SQRT2 = math.sqrt(2.0)
_LOG2 = math.log(2.0)
_LOG2PI = math.log(2.0 * math.pi)


def log1p_(x):
    if x != x:
        return x
    if x == -1.0:
        return -_INF
    if x < -1.0:
        return _NAN
    return math.log1p(x)


def exprel(x):
    if x == 0.0:
        return 1.0
    if x != x:
        return x
    if x == _INF:
        return _INF
    try:
        return math.expm1(x) / x
    except OverflowError:
        return _INF


def versin_ratio(x):
    if x != x:
        return x
    if math.isinf(x):
        return 0.0
    if x == 0.0:
        return 0.5
    h = x / 2.0
    s = math.sin(h) / h
    return 0.5 * s * s


def small_root(a, b, c):
    if c == 0.0:
        return 0.0
    if a == 0.0:
        if b == 0.0:
            return _NAN
        return -c / b
    if not all(math.isfinite(v) for v in (a, b, c)):
        d = b * b - 4.0 * a * c
        if d < 0:
            return _NAN
        q = -(b + math.copysign(math.sqrt(d), b)) / 2.0
        return c / q
    mx = max(abs(a), abs(b), abs(c))
    e = math.frexp(mx)[1]
    a = math.ldexp(a, -e)
    b = math.ldexp(b, -e)
    c = math.ldexp(c, -e)
    if c == 0.0:
        return 0.0
    fa, fb, fc = Fraction(a), Fraction(b), Fraction(c)
    dd = fb * fb - 4 * fa * fc
    if dd < 0:
        return _NAN
    sd = math.sqrt(float(dd))
    q = -(b + math.copysign(sd, b)) / 2.0
    if q == 0.0:
        return _NAN
    return c / q


def hypot2(x, y):
    return math.hypot(x, y)


def logaddexp(a, b):
    if a != a or b != b:
        return _NAN
    if a == b:
        return a + _LOG2
    m = a if a > b else b
    return m + math.log1p(math.exp(-abs(a - b)))


def sigmoid(x):
    if x != x:
        return x
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def rel_kinetic(m, beta):
    if beta != beta:
        return beta
    ab = abs(beta)
    if ab > 1.0:
        return _NAN
    if ab == 1.0:
        return m * _INF
    s = math.sqrt((1.0 - ab) * (1.0 + ab))
    return m * (ab * ab) / (s * (1.0 + s))


def gamma_eps(eps):
    if eps != eps:
        return eps
    if eps < 0.0 or eps > 2.0:
        return _NAN
    if eps == 0.0 or eps == 2.0:
        return _INF
    d = math.sqrt(eps) * math.sqrt(2.0 - eps)
    return 1.0 / d


def pendulum_period(L, g, theta0):
    c = math.cos(theta0 / 2.0)
    if c != c:
        return _NAN
    if c < 0.0:
        return _NAN
    if c == 0.0:
        return _INF
    a, b = 1.0, c
    for _ in range(200):
        if abs(a - b) <= 2.2e-16 * a:
            break
        a, b = 0.5 * (a + b), math.sqrt(a * b)
    agm = 0.5 * (a + b)
    return 2.0 * math.pi * math.sqrt(L / g) / agm


def great_circle(R, lat1, lon1, lat2, lon2):
    dlam = lon2 - lon1
    sh = math.sin(dlam / 2.0)
    t = 2.0 * sh * sh
    c1, c2 = math.cos(lat1), math.cos(lat2)
    s1 = math.sin(lat1)
    x = c2 * math.sin(dlam)
    y = math.sin(lat2 - lat1) + s1 * c2 * t
    num = math.hypot(x, y)
    den = math.cos(lat2 - lat1) - c1 * c2 * t
    return R * math.atan2(num, den)


def vector_angle(ax, ay, az, bx, by, bz):
    na = math.hypot(ax, ay, az)
    nb = math.hypot(bx, by, bz)
    ux, uy, uz = ax / na, ay / na, az / na
    vx, vy, vz = bx / nb, by / nb, bz / nb
    diff = math.hypot(ux - vx, uy - vy, uz - vz)
    summ = math.hypot(ux + vx, uy + vy, uz + vz)
    return 2.0 * math.atan2(diff, summ)


def triangle_area(a, b, c):
    a, b, c = sorted((abs(a), abs(b), abs(c)), reverse=True)
    f1 = a + (b + c)
    f2 = c - (a - b)
    f3 = c + (a - b)
    f4 = a + (b - c)
    if f2 < 0.0 or f4 < 0.0:
        return _NAN
    p = f1 * f2 * f3 * f4
    if math.isfinite(p) and p > 1e-290:
        return 0.25 * math.sqrt(p)
    return 0.25 * math.sqrt(f1) * math.sqrt(f2) * math.sqrt(f3) * math.sqrt(f4)


def compound(P, r, n, t):
    if math.isinf(n):
        try:
            return P * math.exp(r * t)
        except OverflowError:
            return math.copysign(_INF, P)
    z = r / n
    base = 1.0 + z
    if base <= 0.0:
        try:
            return P * base ** (n * t)
        except (OverflowError, ZeroDivisionError, ValueError):
            return _NAN
    try:
        return P * math.exp(n * t * math.log1p(z))
    except OverflowError:
        return math.copysign(_INF, P)


def geom_sum(a, r, n):
    if n <= 0 or a == 0.0:
        return 0.0
    if r == 1.0:
        return a * n
    if r == 0.0:
        return a
    ar = abs(r)
    if 0.5 < ar < 2.0:
        lr = math.log1p(ar - 1.0)
    else:
        lr = math.log(ar)
    nl = float(n) * lr
    neg = r < 0.0
    odd = bool(n & 1)
    if nl > 700.0:
        # r**n dominates; sum ~ a * r**n / (r - 1)
        try:
            mag = math.exp(math.log(abs(a)) + nl - math.log(abs(r - 1.0)))
        except OverflowError:
            mag = _INF
        sign = 1.0
        if a < 0:
            sign = -sign
        if neg and odd:
            sign = -sign
        if r - 1.0 < 0:
            sign = -sign
        return sign * mag
    if neg and odd:
        num = 1.0 + math.exp(nl)
    else:
        num = -math.expm1(nl)
    return a * (num / (1.0 - r))


def midpoint(a, b):
    s = a + b
    if math.isinf(s) and math.isfinite(a) and math.isfinite(b):
        return a / 2.0 + b / 2.0
    return s / 2.0


def normal_cdf(x):
    return 0.5 * math.erfc(-x / _SQRT2)


def _lncdf_asym(x):
    # x very negative
    y = 1.0 / (x * x)
    term = 1.0
    ssum = 1.0
    for k in range(1, 12):
        term *= -(2 * k - 1) * y
        ssum += term
    return -0.5 * x * x - math.log(-x) - 0.5 * _LOG2PI + math.log(ssum)


def log_normal_cdf(x):
    if x != x:
        return x
    if x > 0.0:
        return math.log1p(-0.5 * math.erfc(x / _SQRT2))
    if x < -30.0:
        if math.isinf(x):
            return -_INF
        return _lncdf_asym(x)
    return math.log(0.5 * math.erfc(-x / _SQRT2))


def _eps_stirling(x):
    x = float(x)
    x2 = x * x
    return (1.0 / (12.0 * x)) - (1.0 / (360.0 * x * x2)) \
        + (1.0 / (1260.0 * x * x2 * x2)) - (1.0 / (1680.0 * x * x2 * x2 * x2))


def log_binom(n, k):
    if n < 0:
        return _NAN
    if k < 0 or k > n:
        return -_INF
    k = min(k, n - k)
    if k == 0:
        return 0.0
    m = n - k
    if k <= 50:
        s = 0.0
        for i in range(1, k + 1):
            s += math.log1p(m / i)
        return s
    p = k / n
    main = -k * math.log(p) - m * math.log1p(-p)
    try:
        r = n / (k * m)
        if r == 0.0:
            raise OverflowError
        lg = math.log(r)
    except OverflowError:
        lg = math.log(n) - math.log(k) - math.log(m)
    corr = _eps_stirling(n) - _eps_stirling(k) - _eps_stirling(m)
    return main + 0.5 * (lg - _LOG2PI) + corr


def planck_x(x):
    if x != x:
        return x
    if x == 0.0:
        return 0.0
    if x > 500.0:
        if x > 1e100:
            return 0.0
        return x ** 3 * math.exp(-x)
    try:
        return x ** 3 / math.expm1(x)
    except OverflowError:
        return _INF


def sinc(x):
    if x == 0.0:
        return 1.0
    if x != x:
        return x
    if math.isinf(x):
        return 0.0
    return math.sin(x) / x


def drag_time(m, g, k, f):
    if f != f:
        return f
    if abs(f) > 1.0:
        return _NAN
    if f == 1.0:
        return _INF
    if f == -1.0:
        return -_INF
    r = m / (g * k) if math.isfinite(g * k) and g * k != 0.0 else 0.0
    if r != 0.0 and math.isfinite(r) and r > 1e-290:
        pre = math.sqrt(r)
    else:
        pre = math.sqrt(m) / math.sqrt(g) / math.sqrt(k)
    return pre * math.atanh(f)


def cbrt_real(x):
    if x == 0.0 or x != x or math.isinf(x):
        return x
    cb = getattr(math, "cbrt", None)
    if cb is not None:
        return cb(x)
    y = math.copysign(abs(x) ** (1.0 / 3.0), x)
    for _ in range(2):
        y2 = y * y
        if y2 != 0.0 and math.isfinite(y2):
            y = y - (y * y2 - x) / (3.0 * y2)
    return y


def _asinh1_parts():
    P = 256
    S = math.isqrt(2 << (2 * P))
    z = (S << P) // ((2 << P) + S)
    z2 = (z * z) >> P
    term = z
    total = 0
    k = 1
    while term:
        total += term // k
        term = (term * z2) >> P
        k += 2
    x0 = Fraction(2 * total, 1 << P)
    hi = float(x0)
    lo = float(x0 - Fraction(hi))
    return hi, lo


_X0_HI, _X0_LO = _asinh1_parts()


def log_sinh(x):
    if x != x:
        return x
    if x < 0.0:
        return _NAN
    if x == 0.0:
        return -_INF
    if math.isinf(x):
        return _INF
    if x >= 20.0:
        return x + math.log1p(-math.exp(-2.0 * x)) - _LOG2
    d = (x - _X0_HI) - _X0_LO
    if abs(d) < 0.5:
        sh = math.sinh(d / 2.0)
        s = 2.0 * sh * sh + _SQRT2 * math.sinh(d)
        return math.log1p(s)
    return math.log(math.sinh(x))


def softplus(x):
    if x != x:
        return x
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    r = m / k
    if r > 1e-290 and math.isfinite(r):
        return 2.0 * math.pi * math.sqrt(r)
    return 2.0 * math.pi * (math.sqrt(m) / math.sqrt(k))


def projectile_range(v, theta, g):
    return (v * math.sin(2.0 * theta)) * v / g


def orbital_period(a, GM):
    return 2.0 * math.pi * a * math.sqrt(a / GM)


def kinetic_energy(m, v):
    return (0.5 * m * v) * v
