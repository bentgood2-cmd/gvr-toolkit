import math

_PI = math.pi


def log1p_(x):
    return math.log1p(x)


def exprel(x):
    if x == 0.0:
        return 1.0
    return math.expm1(x) / x


def versin_ratio(x):
    if x == 0.0:
        return 0.5
    h = 0.5 * x
    s = math.sin(h) / h
    return 0.5 * s * s


def small_root(a, b, c):
    s = math.sqrt(a * c)
    ab = abs(b)
    disc = (ab - 2.0 * s) * (ab + 2.0 * s)
    sq = math.sqrt(disc)
    q = -0.5 * (b + math.copysign(sq, b))
    r1 = q / a
    r2 = c / q
    return r1 if abs(r1) < abs(r2) else r2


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
    omb2 = (1.0 - beta) * (1.0 + beta)
    g = 1.0 / math.sqrt(omb2)
    return m * beta * beta / (omb2 * (g + 1.0))


def gamma_eps(eps):
    return 1.0 / math.sqrt(eps * (2.0 - eps))


def _agm(a, b):
    for _ in range(100):
        if a == b:
            break
        an = 0.5 * (a + b)
        bn = math.sqrt(a * b)
        if abs(an - bn) <= 1e-17 * an:
            a, b = an, bn
            break
        a, b = an, bn
    return 0.5 * (a + b)


def pendulum_period(L, g, theta0):
    k = math.cos(0.5 * theta0)
    return 2.0 * _PI * math.sqrt(L / g) / _agm(1.0, k)


def great_circle(R, lat1, lon1, lat2, lon2):
    dl = lon2 - lon1
    s1, c1 = math.sin(lat1), math.cos(lat1)
    s2, c2 = math.sin(lat2), math.cos(lat2)
    sh = math.sin(0.5 * dl)
    t1 = c2 * math.sin(dl)
    t2 = math.sin(lat2 - lat1) + s1 * c2 * 2.0 * sh * sh
    num = math.hypot(t1, t2)
    den = s1 * s2 + c1 * c2 * math.cos(dl)
    return R * math.atan2(num, den)


def vector_angle(ax, ay, az, bx, by, bz):
    na = math.sqrt(ax * ax + ay * ay + az * az)
    nb = math.sqrt(bx * bx + by * by + bz * bz)
    ux, uy, uz = ax / na, ay / na, az / na
    vx, vy, vz = bx / nb, by / nb, bz / nb
    d = math.sqrt((ux - vx) ** 2 + (uy - vy) ** 2 + (uz - vz) ** 2)
    s = math.sqrt((ux + vx) ** 2 + (uy + vy) ** 2 + (uz + vz) ** 2)
    return 2.0 * math.atan2(d, s)


def triangle_area(a, b, c):
    a, b, c = sorted((a, b, c), reverse=True)
    p = (a + (b + c)) * (c - (a - b)) * (c + (a - b)) * (a + (b - c))
    if p < 0.0:
        p = 0.0
    return 0.25 * math.sqrt(p)


def compound(P, r, n, t):
    return P * math.exp(n * t * math.log1p(r / n))


def geom_sum(a, r, n):
    d = r - 1.0
    if d == 0.0:
        return a * float(n)
    L = math.log1p(d)
    return a * math.expm1(n * L) / d


def midpoint(a, b):
    return a * 0.5 + b * 0.5


def normal_cdf(x):
    return 0.5 * math.erfc(-x * 0.7071067811865476)


def log_normal_cdf(x):
    if x > 0.0:
        return math.log1p(-0.5 * math.erfc(x * 0.7071067811865476))
    if x >= -35.0:
        return math.log(0.5 * math.erfc(-x * 0.7071067811865476))
    # asymptotic series for the far lower tail
    y = 1.0 / (x * x)
    ser = 1.0
    term = 1.0
    for j in range(1, 9):
        term *= -(2 * j - 1) * y
        ser += term
    return (-0.5 * x * x - math.log(-x)
            - 0.5 * math.log(2.0 * _PI) + math.log(ser))


def _stir(m):
    m = float(m)
    i = 1.0 / m
    i2 = i * i
    return i * (1.0 / 12.0 - i2 * (1.0 / 360.0 - i2 * (1.0 / 1260.0)))


def log_binom(n, k):
    n = int(n)
    k = int(k)
    if k > n - k:
        k = n - k
    if k <= 0:
        return 0.0
    if k <= 200:
        return math.log(math.comb(n, k))
    nf = float(n)
    kf = float(k)
    mf = float(n - k)
    main = -kf * math.log(kf / nf) - mf * math.log1p(-kf / nf)
    half = 0.5 * (math.log(nf) - math.log(2.0 * _PI)
                  - math.log(kf) - math.log(mf))
    return main + half + _stir(n) - _stir(k) - _stir(n - k)


def planck_x(x):
    return x * x * x / math.expm1(x)


def sinc(x):
    if x == 0.0:
        return 1.0
    return math.sin(x) / x


def drag_time(m, g, k, f):
    return math.sqrt(m / (g * k)) * math.atanh(f)


def cbrt_real(x):
    if x == 0.0:
        return 0.0
    if hasattr(math, "cbrt"):
        return math.cbrt(x)
    ax = abs(x)
    y = ax ** (1.0 / 3.0)
    y = y - (y * y * y - ax) / (3.0 * y * y)
    return math.copysign(y, x)


def log_sinh(x):
    if x > 20.0:
        return x - math.log(2.0) + math.log1p(-math.exp(-2.0 * x))
    return math.log(math.sinh(x))


def softplus(x):
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    return 2.0 * _PI * math.sqrt(m / k)


def projectile_range(v, theta, g):
    return v * v * math.sin(2.0 * theta) / g


def orbital_period(a, GM):
    return 2.0 * _PI * a * math.sqrt(a / GM)


def kinetic_energy(m, v):
    return 0.5 * m * v * v
