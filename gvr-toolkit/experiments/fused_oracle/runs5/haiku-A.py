import math

_LN2 = math.log(2.0)
_LOG2PI = math.log(2.0 * math.pi)
_SQRT2 = math.sqrt(2.0)


def log1p_(x):
    return math.log1p(x)


def exprel(x):
    if x == 0.0:
        return 1.0
    return math.expm1(x) / x


def _sinc(t):
    if t == 0.0:
        return 1.0
    return math.sin(t) / t


def versin_ratio(x):
    s = _sinc(0.5 * x)
    return 0.5 * s * s


def small_root(a, b, c):
    disc = b * b - 4.0 * a * c
    s = math.sqrt(disc)
    q = -0.5 * (b + math.copysign(s, b))
    return c / q


def hypot2(x, y):
    return math.hypot(x, y)


def logaddexp(a, b):
    if a < b:
        a, b = b, a
    return a + math.log1p(math.exp(b - a))


def sigmoid(x):
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def rel_kinetic(m, beta):
    # gamma - 1 = beta^2 / (sqrt(s) * (1 + sqrt(s))), s = 1 - beta^2
    s = (1.0 - beta) * (1.0 + beta)
    rs = math.sqrt(s)
    return m * beta * beta / (rs * (1.0 + rs))


def gamma_eps(eps):
    return 1.0 / math.sqrt(eps * (2.0 - eps))


def pendulum_period(L, g, theta0):
    # T = 2*pi*sqrt(L/g) / AGM(1, cos(theta0/2))
    a = 1.0
    b = math.cos(0.5 * theta0)
    for _ in range(100):
        a, b = 0.5 * (a + b), math.sqrt(a * b)
        if abs(a - b) <= 1e-15 * a:
            break
    return 2.0 * math.pi * math.sqrt(L / g) / a


def great_circle(R, lat1, lon1, lat2, lon2):
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    sdl = math.sin(0.5 * dlon)
    x = math.cos(lat2) * math.sin(dlon)
    y = math.sin(dlat) + math.sin(lat1) * math.cos(lat2) * 2.0 * sdl * sdl
    num = math.hypot(x, y)
    den = math.sin(lat1) * math.sin(lat2) + math.cos(lat1) * math.cos(lat2) * math.cos(dlon)
    return R * math.atan2(num, den)


def vector_angle(ax, ay, az, bx, by, bz):
    na = math.hypot(math.hypot(ax, ay), az)
    nb = math.hypot(math.hypot(bx, by), bz)
    ux, uy, uz = ax / na, ay / na, az / na
    vx, vy, vz = bx / nb, by / nb, bz / nb
    dx, dy, dz = ux - vx, uy - vy, uz - vz
    sx, sy, sz = ux + vx, uy + vy, uz + vz
    dn = math.hypot(math.hypot(dx, dy), dz)
    sn = math.hypot(math.hypot(sx, sy), sz)
    return 2.0 * math.atan2(dn, sn)


def triangle_area(a, b, c):
    a, b, c = sorted((a, b, c), reverse=True)
    t = (a + (b + c)) * (c - (a - b)) * (c + (a - b)) * (a + (b - c))
    return 0.25 * math.sqrt(max(t, 0.0))


def compound(P, r, n, t):
    return P * math.exp(n * t * math.log1p(r / n))


def geom_sum(a, r, n):
    d = r - 1.0
    if d == 0.0:
        return a * float(n)
    L = math.log1p(d)
    return a * math.expm1(n * L) / d


def midpoint(a, b):
    return 0.5 * a + 0.5 * b


def normal_cdf(x):
    if x > 0.0:
        return 1.0 - 0.5 * math.erfc(x / _SQRT2)
    return 0.5 * math.erfc(-x / _SQRT2)


def log_normal_cdf(x):
    if x < -30.0:
        # Mills-ratio asymptotic series
        z2 = x * x
        term = 1.0
        s = 1.0
        for k in range(1, 60):
            term *= -(2 * k - 1) / z2
            s += term
            if abs(term) < 1e-17:
                break
        return -0.5 * z2 - math.log(-x) - 0.5 * _LOG2PI + math.log(s)
    if x > 0.0:
        return math.log1p(-0.5 * math.erfc(x / _SQRT2))
    return math.log(0.5 * math.erfc(-x / _SQRT2))


def _stirling_delta(m):
    # Correction term of ln(m!) - [m ln m - m + 0.5 ln(2 pi m)], valid for m >= 20
    m2 = 1.0 / (m * m)
    return (1.0 / 12.0 - m2 * (1.0 / 360.0 - m2 * (1.0 / 1260.0 - m2 / 1680.0))) / m


def log_binom(n, k):
    n = int(n)
    k = int(k)
    if k > n - k:
        k = n - k
    if k == 0:
        return 0.0
    if k < 20:
        s = 0.0
        for i in range(k):
            s += math.log(n - i) - math.log(i + 1)
        return s
    N = float(n)
    K = float(k)
    M = float(n - k)
    term1 = -K * math.log(K / N) - M * math.log(M / N)
    return (term1
            + 0.5 * (math.log(N) - math.log(K) - math.log(M) - _LOG2PI)
            + _stirling_delta(N) - _stirling_delta(K) - _stirling_delta(M))


def planck_x(x):
    return x * x * x / math.expm1(x)


def sinc(x):
    return _sinc(x)


def drag_time(m, g, k, f):
    return math.sqrt(m / (g * k)) * 0.5 * math.log1p(2.0 * f / (1.0 - f))


def cbrt_real(x):
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def log_sinh(x):
    if x < 1.0:
        return math.log(math.sinh(x))
    return x - _LN2 + math.log1p(-math.exp(-2.0 * x))


def softplus(x):
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    return 2.0 * math.pi * math.sqrt(m / k)


def projectile_range(v, theta, g):
    return v * v * math.sin(2.0 * theta) / g


def orbital_period(a, GM):
    return 2.0 * math.pi * a * math.sqrt(a / GM)


def kinetic_energy(m, v):
    return 0.5 * m * v * v
