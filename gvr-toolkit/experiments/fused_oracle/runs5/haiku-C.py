import math

_TAU = 2.0 * math.pi
_LN2 = math.log(2.0)


def _agm(a, b):
    for _ in range(200):
        a, b = 0.5 * (a + b), math.sqrt(a * b)
        if abs(a - b) <= 2e-16 * a:
            break
    return 0.5 * (a + b)


def log1p_(x):
    return math.log1p(x)


def exprel(x):
    if x == 0.0:
        return 1.0
    return math.expm1(x) / x


def versin_ratio(x):
    if x == 0.0:
        return 0.5
    y = 0.5 * x
    s = math.sin(y) / y
    return 0.5 * s * s


def small_root(a, b, c):
    d = b * b - 4.0 * a * c
    sd = math.sqrt(d)
    q = -0.5 * (b + math.copysign(sd, b))
    x1 = q / a
    x2 = c / q
    return x1 if abs(x1) <= abs(x2) else x2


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
    omb2 = (1.0 - beta) * (1.0 + beta)   # 1 - beta^2, exact-ish near beta = 1
    g = 1.0 / math.sqrt(omb2)
    # gamma - 1 = beta^2 / (omb2 * (gamma + 1))
    return m * (beta * beta) / (omb2 * (g + 1.0))


def gamma_eps(eps):
    # 1 - beta^2 = eps * (2 - eps) with beta = 1 - eps
    return 1.0 / math.sqrt(eps * (2.0 - eps))


def pendulum_period(L, g, theta0):
    return _TAU * math.sqrt(L / g) / _agm(1.0, math.cos(0.5 * theta0))


def great_circle(R, lat1, lon1, lat2, lon2):
    dphi = lat2 - lat1
    dlam = lon2 - lon1
    s1 = math.sin(0.5 * dphi)
    s2 = math.sin(0.5 * dlam)
    c1 = math.cos(lat1)
    c2 = math.cos(lat2)
    h = s1 * s1 + c1 * c2 * s2 * s2
    if h < 0.5:
        if h < 0.0:
            h = 0.0
        ang = 2.0 * math.asin(math.sqrt(h))
    else:
        # Vincenty form, well conditioned near antipodal points
        sl = math.sin(dlam)
        cl = math.cos(dlam)
        sa = math.sin(lat1)
        sb = math.sin(lat2)
        num = math.hypot(c2 * sl, c1 * sb - sa * c2 * cl)
        den = sa * sb + c1 * c2 * cl
        ang = math.atan2(num, den)
    return R * ang


def vector_angle(ax, ay, az, bx, by, bz):
    cx = ay * bz - az * by
    cy = az * bx - ax * bz
    cz = ax * by - ay * bx
    cross = math.hypot(cx, cy, cz)
    dot = ax * bx + ay * by + az * bz
    return math.atan2(cross, dot)


def triangle_area(a, b, c):
    # Kahan's numerically stable form of Heron's formula
    a, b, c = sorted((a, b, c), reverse=True)
    t = (a + (b + c)) * (c - (a - b)) * (c + (a - b)) * (a + (b - c))
    return 0.25 * math.sqrt(max(t, 0.0))


def compound(P, r, n, t):
    n = float(n)
    x = n * float(t) * math.log1p(r / n)
    return P * math.exp(x)


def geom_sum(a, r, n):
    d = r - 1.0          # exact for r in [0.5, 2]
    n = float(n)
    if d == 0.0:
        return a * n
    return a * math.expm1(n * math.log1p(d)) / d


def midpoint(a, b):
    return 0.5 * a + 0.5 * b


def normal_cdf(x):
    return 0.5 * math.erfc(-x / _LN2 * 0.0 - x / math.sqrt(2.0))


def log_normal_cdf(x):
    if x > 0.0:
        return math.log1p(-0.5 * math.erfc(x / math.sqrt(2.0)))
    if x > -20.0:
        return math.log(0.5 * math.erfc(-x / math.sqrt(2.0)))
    # Asymptotic (Mills ratio) series for the far lower tail
    z = -x
    z2 = z * z
    term = 1.0
    s = 1.0
    for k in range(1, 200):
        term *= -(2.0 * k - 1.0) / z2
        s += term
        if abs(term) < 1e-18:
            break
    return -0.5 * z2 - math.log(z) - 0.5 * math.log(2.0 * math.pi) + math.log(s)


def log_binom(n, k):
    n = int(n)
    k = int(k)
    kk = min(k, n - k)
    if kk <= 0:
        return 0.0
    if kk <= 100000:
        s = 0.0
        for i in range(1, kk + 1):
            # ratio >= 2 here, so each log term is well conditioned and positive
            s += math.log((n - kk + i) / i)
        return s
    return math.lgamma(n + 1) - math.lgamma(kk + 1) - math.lgamma(n - kk + 1)


def planck_x(x):
    return (x * x * x) / math.expm1(x)


def sinc(x):
    if x == 0.0:
        return 1.0
    return math.sin(x) / x


def drag_time(m, g, k, f):
    atanh_f = 0.5 * math.log1p(2.0 * f / (1.0 - f))
    return math.sqrt(m / (g * k)) * atanh_f


def cbrt_real(x):
    if x == 0.0:
        return 0.0
    ax = abs(x)
    y = ax ** (1.0 / 3.0)
    y = y - (y * y * y - ax) / (3.0 * y * y)   # one Newton step
    return math.copysign(y, x)


def log_sinh(x):
    return x - _LN2 + math.log(-math.expm1(-2.0 * x))


def softplus(x):
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    return _TAU * math.sqrt(m / k)


def projectile_range(v, theta, g):
    return v * v * math.sin(2.0 * theta) / g


def orbital_period(a, GM):
    return _TAU * a * math.sqrt(a / GM)


def kinetic_energy(m, v):
    return 0.5 * m * (v * v)
