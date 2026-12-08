import math
from fractions import Fraction

_LOG_2PI = math.log(2.0 * math.pi)


def log1p_(x):
    return math.log1p(x)


def exprel(x):
    if abs(x) < 1e-5:
        return 1.0 + x * (0.5 + x * (1.0 / 6.0 + x * (1.0 / 24.0)))
    return math.expm1(x) / x


def _sinc(x):
    if abs(x) < 1e-4:
        x2 = x * x
        return 1.0 - x2 * (1.0 / 6.0 - x2 / 120.0)
    return math.sin(x) / x


def sinc(x):
    return _sinc(x)


def versin_ratio(x):
    s = _sinc(0.5 * x)
    return 0.5 * s * s


def small_root(a, b, c):
    d = b * b - 4.0 * a * c
    sd = math.sqrt(d)
    if b >= 0.0:
        q = -0.5 * (b + sd)
    else:
        q = -0.5 * (b - sd)
    r1 = q / a
    r2 = c / q
    return r1 if abs(r1) < abs(r2) else r2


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
    omb = (1.0 - beta) * (1.0 + beta)  # 1 - beta^2 without cancellation
    g2 = 1.0 / omb
    g = math.sqrt(g2)
    # gamma - 1 = beta^2 gamma^2 / (gamma + 1)
    return m * (beta * beta) * g2 / (g + 1.0)


def gamma_eps(eps):
    # beta = 1 - eps, so 1 - beta^2 = eps * (2 - eps) exactly
    return 1.0 / math.sqrt(eps * (2.0 - eps))


def _agm(a, b):
    for _ in range(200):
        if abs(a - b) <= 4e-16 * a:
            break
        a, b = 0.5 * (a + b), math.sqrt(a * b)
    return a


def pendulum_period(L, g, theta0):
    kp = math.cos(0.5 * theta0)  # complementary modulus of k = sin(theta0/2)
    K = math.pi / (2.0 * _agm(1.0, kp))
    return 4.0 * math.sqrt(L / g) * K


def great_circle(R, lat1, lon1, lat2, lon2):
    dphi = lat2 - lat1
    dlam = lon2 - lon1
    s = math.sin(0.5 * dlam)
    c1 = math.cos(lat2) * math.sin(dlam)
    c2 = math.sin(dphi) + 2.0 * math.sin(lat1) * math.cos(lat2) * s * s
    den = math.sin(lat1) * math.sin(lat2) + math.cos(lat1) * math.cos(lat2) * math.cos(dlam)
    return R * math.atan2(math.hypot(c1, c2), den)


def vector_angle(ax, ay, az, bx, by, bz):
    na = math.hypot(ax, ay, az)
    nb = math.hypot(bx, by, bz)
    ux, uy, uz = ax / na, ay / na, az / na
    vx, vy, vz = bx / nb, by / nb, bz / nb
    cx = uy * vz - uz * vy
    cy = uz * vx - ux * vz
    cz = ux * vy - uy * vx
    s = math.hypot(cx, cy, cz)
    c = ux * vx + uy * vy + uz * vz
    return math.atan2(s, c)


def triangle_area(a, b, c):
    A = Fraction(a)
    B = Fraction(b)
    C = Fraction(c)
    # 16 * Area^2 computed exactly, then a single rounding
    P = (A + B + C) * (-A + B + C) * (A - B + C) * (A + B - C)
    return math.sqrt(float(P)) / 4.0


def compound(P, r, n, t):
    return P * math.exp(n * t * math.log1p(r / n))


def geom_sum(a, r, n):
    d = r - 1.0  # exact for r in [0.5, 1.5]
    if d == 0.0:
        return a * float(n)
    return a * math.expm1(n * math.log1p(d)) / d


def midpoint(a, b):
    return 0.5 * a + 0.5 * b


def normal_cdf(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def log_normal_cdf(x):
    if x <= -10.0:
        # Mills ratio continued fraction: Phi(x) = phi(x) / w, w = z + 1/(z + 2/(z + ...))
        z = -x
        w = z
        for k in range(300, 0, -1):
            w = z + k / w
        return -0.5 * x * x - 0.5 * _LOG_2PI - math.log(w)
    if x >= 0.0:
        return math.log1p(-0.5 * math.erfc(x / math.sqrt(2.0)))
    return math.log(0.5 * math.erfc(-x / math.sqrt(2.0)))


def _stirling_corr(x):
    x2 = x * x
    return (1.0 / 12.0 - (1.0 / 360.0 - (1.0 / 1260.0 - x2 / 1680.0) / x2) / x2) / x


def log_binom(n, k):
    K = min(k, n - k)
    if K <= 10000:
        return math.log(math.comb(n, K))
    nf = float(n)
    Kf = float(K)
    m = nf - Kf
    p = Kf / nf
    return (-Kf * math.log(p) - m * math.log1p(-p)
            + 0.5 * (math.log(nf) - _LOG_2PI - math.log(Kf) - math.log(m))
            + _stirling_corr(nf) - _stirling_corr(Kf) - _stirling_corr(m))


def planck_x(x):
    return (x * x * x) / math.expm1(x)


def drag_time(m, g, k, f):
    return math.sqrt(m / (g * k)) * math.atanh(f)


def cbrt_real(x):
    if x == 0.0:
        return 0.0
    a = abs(x)
    r = a ** (1.0 / 3.0)
    r = r - (r * r * r - a) / (3.0 * r * r)  # one Newton step
    return r if x > 0.0 else -r


def log_sinh(x):
    if x < 1e-5:
        return math.log(x) + math.log1p(x * x / 6.0)
    if x < 20.0:
        return math.log(math.sinh(x))
    return x - math.log(2.0) + math.log1p(-math.exp(-2.0 * x))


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
