import math

_SQRT2 = math.sqrt(2.0)
_LOG2PI = math.log(2.0 * math.pi)
_TWO_PI = 2.0 * math.pi


def _sinc(x):
    if x == 0.0:
        return 1.0
    return math.sin(x) / x


def _delta(m):
    # Stirling remainder: ln(m!) = m ln m - m + 0.5 ln(2 pi m) + _delta(m)
    im = 1.0 / m
    im2 = im * im
    return im * (1.0 / 12.0 - im2 * (1.0 / 360.0 - im2 * (1.0 / 1260.0 - im2 / 1680.0)))


def log1p_(x):
    return math.log1p(x)


def exprel(x):
    if x == 0.0:
        return 1.0
    return math.expm1(x) / x


def versin_ratio(x):
    s = _sinc(0.5 * x)
    return 0.5 * s * s


def small_root(a, b, c):
    disc = b * b - 4.0 * a * c
    sq = math.sqrt(disc)
    if b >= 0.0:
        q = -0.5 * (b + sq)
    else:
        q = -0.5 * (b - sq)
    r1 = q / a
    r2 = c / q
    return r1 if abs(r1) <= abs(r2) else r2


def hypot2(x, y):
    return math.hypot(x, y)


def logaddexp(a, b):
    if a >= b:
        m, d = a, b - a
    else:
        m, d = b, a - b
    return m + math.log1p(math.exp(d))


def sigmoid(x):
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def rel_kinetic(m, beta):
    # gamma - 1 = beta^2 / (s (1 + s)) with s = sqrt(1 - beta^2), 1 - beta^2 formed as (1-beta)(1+beta)
    s = math.sqrt((1.0 - beta) * (1.0 + beta))
    gm1 = beta * beta / (s * (1.0 + s))
    return m * gm1


def gamma_eps(eps):
    return 1.0 / math.sqrt(eps * (2.0 - eps))


def pendulum_period(L, g, theta0):
    # T = 2 pi sqrt(L/g) / AGM(1, cos(theta0/2))
    a, b = 1.0, math.cos(0.5 * theta0)
    for _ in range(100):
        a, b = 0.5 * (a + b), math.sqrt(a * b)
        if abs(a - b) <= 1e-16 * a:
            break
    return _TWO_PI * math.sqrt(L / g) / a


def great_circle(R, lat1, lon1, lat2, lon2):
    s1 = math.sin(0.5 * (lat2 - lat1))
    s2 = math.sin(0.5 * (lon2 - lon1))
    a = s1 * s1 + math.cos(lat1) * math.cos(lat2) * s2 * s2
    a = min(1.0, max(0.0, a))
    return R * 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def vector_angle(ax, ay, az, bx, by, bz):
    cx = ay * bz - az * by
    cy = az * bx - ax * bz
    cz = ax * by - ay * bx
    cn = math.hypot(cx, cy, cz)
    d = ax * bx + ay * by + az * bz
    return math.atan2(cn, d)


def triangle_area(a, b, c):
    # Kahan's numerically stable form
    x, y, z = sorted((a, b, c), reverse=True)
    return 0.25 * math.sqrt((x + (y + z)) * (z - (x - y)) * (z + (x - y)) * (x + (y - z)))


def compound(P, r, n, t):
    n = float(n)
    y = n * math.log1p(r / n) * t
    return P * math.exp(y)


def geom_sum(a, r, n):
    d = r - 1.0
    n = float(n)
    if d == 0.0:
        return a * n
    return a * math.expm1(n * math.log1p(d)) / d


def midpoint(a, b):
    return 0.5 * a + 0.5 * b


def normal_cdf(x):
    return 0.5 * math.erfc(-x / _SQRT2)


def log_normal_cdf(x):
    if x > 0.0:
        return math.log1p(-0.5 * math.erfc(x / _SQRT2))
    if x >= -20.0:
        return math.log(0.5 * math.erfc(-x / _SQRT2))
    # Mills-ratio asymptotic series for the far lower tail
    x2 = x * x
    inv = 1.0 / x2
    t = 1.0
    s = 1.0
    for k in range(1, 13):
        t *= -(2 * k - 1) * inv
        s += t
    return -0.5 * x2 - 0.5 * _LOG2PI - math.log(-x) + math.log(s)


def log_binom(n, k):
    n = int(n)
    k = int(k)
    k = min(k, n - k)
    if k <= 0:
        return 0.0
    if k <= 50:
        s = 0.0
        for i in range(1, k + 1):
            s += math.log((n - k + i) / i)
        return s
    nf = float(n)
    p = k / nf
    q = (n - k) / nf
    H = -p * math.log(p) - q * math.log1p(-p)
    return (nf * H - 0.5 * math.log(_TWO_PI * nf * p * q)
            + _delta(nf) - _delta(float(k)) - _delta(float(n - k)))


def planck_x(x):
    return x * x / math.expm1(x) * x


def sinc(x):
    return _sinc(x)


def drag_time(m, g, k, f):
    return math.sqrt(m / (g * k)) * math.atanh(f)


def cbrt_real(x):
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def log_sinh(x):
    if x <= 0.5:
        return math.log(math.sinh(x))
    if x <= 1.5:
        # sinh(x) - 1 = (u^2 - 2) / (2 (1 + u)), u = expm1(x)
        u = math.expm1(x)
        return math.log1p((u * u - 2.0) / (2.0 * (1.0 + u)))
    if x <= 20.0:
        return math.log(math.sinh(x))
    return x - math.log(2.0) + math.log1p(-math.exp(-2.0 * x))


def softplus(x):
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    return _TWO_PI * math.sqrt(m / k)


def projectile_range(v, theta, g):
    return v * v * math.sin(2.0 * theta) / g


def orbital_period(a, GM):
    return _TWO_PI * math.sqrt(a * a * a / GM)


def kinetic_energy(m, v):
    return 0.5 * m * v * v
