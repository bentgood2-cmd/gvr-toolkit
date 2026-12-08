import math

_SQRT1_2 = math.sqrt(0.5)
_SQRT2 = math.sqrt(2.0)
_HALF_LOG_2PI = 0.5 * math.log(2.0 * math.pi)
_TWO_PI = 2.0 * math.pi

# High-precision fixed-point value of asinh(1) = log(1 + sqrt(2)) = 2*atanh(sqrt(2) - 1),
# used to evaluate log(sinh(x)) accurately near its zero.
_S = 200
_ONE = 1 << _S


def _compute_x0():
    sqrt2 = math.isqrt(2 << (2 * _S))
    z = sqrt2 - _ONE
    z2 = (z * z) >> _S
    p = z
    acc = 0
    k = 0
    while p:
        acc += p // (2 * k + 1)
        p = (p * z2) >> _S
        k += 1
    return 2 * acc


_X0 = _compute_x0()
_X0F = _X0 / _ONE


def log1p_(x):
    x = float(x)
    return math.log1p(x)


def exprel(x):
    x = float(x)
    if x == 0.0:
        return 1.0
    return math.expm1(x) / x


def versin_ratio(x):
    x = float(x)
    h = 0.5 * x
    if h == 0.0:
        return 0.5
    s = math.sin(h) / h
    return 0.5 * s * s


def small_root(a, b, c):
    a = float(a); b = float(b); c = float(c)
    d = b * b - 4.0 * a * c
    if d < 0.0:
        d = 0.0
    q = -0.5 * (b + math.copysign(math.sqrt(d), b))
    return c / q


def hypot2(x, y):
    return math.hypot(float(x), float(y))


def logaddexp(a, b):
    a = float(a); b = float(b)
    if a < b:
        a, b = b, a
    return a + math.log1p(math.exp(b - a))


def sigmoid(x):
    x = float(x)
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def rel_kinetic(m, beta):
    m = float(m); beta = float(beta)
    s = math.sqrt((1.0 - beta) * (1.0 + beta))
    return m * beta * beta / (s * (1.0 + s))


def gamma_eps(eps):
    eps = float(eps)
    return 1.0 / math.sqrt(eps * (2.0 - eps))


def pendulum_period(L, g, theta0):
    L = float(L); g = float(g); theta0 = float(theta0)
    a = 1.0
    b = math.cos(0.5 * theta0)
    for _ in range(100):
        if abs(a - b) <= 1e-15 * a:
            break
        an = 0.5 * (a + b)
        b = math.sqrt(a * b)
        a = an
    agm = 0.5 * (a + b)
    return _TWO_PI * math.sqrt(L / g) / agm


def great_circle(R, lat1, lon1, lat2, lon2):
    R = float(R); lat1 = float(lat1); lon1 = float(lon1)
    lat2 = float(lat2); lon2 = float(lon2)
    dphi = lat2 - lat1
    dlam = lon2 - lon1
    c12 = math.cos(lat1) * math.cos(lat2)
    s1 = math.sin(0.5 * dphi)
    s2 = math.sin(0.5 * dlam)
    h = s1 * s1 + c12 * s2 * s2
    t1 = math.sin(0.5 * (lat1 + lat2))
    t2 = math.cos(0.5 * dlam)
    hc = t1 * t1 + c12 * t2 * t2
    if h < 0.0:
        h = 0.0
    if hc < 0.0:
        hc = 0.0
    return R * 2.0 * math.atan2(math.sqrt(h), math.sqrt(hc))


def vector_angle(ax, ay, az, bx, by, bz):
    ax = float(ax); ay = float(ay); az = float(az)
    bx = float(bx); by = float(by); bz = float(bz)
    na = math.hypot(ax, ay, az)
    nb = math.hypot(bx, by, bz)
    ux, uy, uz = ax / na, ay / na, az / na
    vx, vy, vz = bx / nb, by / nb, bz / nb
    dn = math.hypot(ux - vx, uy - vy, uz - vz)
    sn = math.hypot(ux + vx, uy + vy, uz + vz)
    return 2.0 * math.atan2(dn, sn)


def triangle_area(a, b, c):
    a, b, c = sorted((float(a), float(b), float(c)), reverse=True)
    p = (a + (b + c)) * (c - (a - b)) * (c + (a - b)) * (a + (b - c))
    if p < 0.0:
        p = 0.0
    return 0.25 * math.sqrt(p)


def compound(P, r, n, t):
    P = float(P); r = float(r); n = float(n); t = float(t)
    return P * math.exp(n * t * math.log1p(r / n))


def geom_sum(a, r, n):
    a = float(a); r = float(r)
    n = int(n)
    if r == 1.0:
        return a * n
    d = r - 1.0
    y = n * math.log1p(d)
    return a * (math.expm1(y) / d)


def midpoint(a, b):
    return 0.5 * float(a) + 0.5 * float(b)


def normal_cdf(x):
    x = float(x)
    return 0.5 * math.erfc(-x * _SQRT1_2)


def log_normal_cdf(x):
    x = float(x)
    if x < -20.0:
        t = 1.0 / (x * x)
        term = 1.0
        s = 0.0
        k = 1
        while k < 300:
            term *= -(2 * k - 1) * t
            s += term
            if abs(term) < 1e-18:
                break
            k += 1
        return -0.5 * x * x - math.log(-x) - _HALF_LOG_2PI + math.log1p(s)
    if x <= 0.0:
        return math.log(0.5 * math.erfc(-x * _SQRT1_2))
    return math.log1p(-0.5 * math.erfc(x * _SQRT1_2))


def _stirlerr(m):
    # log(m!) - [(m + 1/2) log m - m + log(sqrt(2 pi))]
    m = float(m)
    if m < 16.0:
        return math.lgamma(m + 1.0) - (m + 0.5) * math.log(m) + m - _HALF_LOG_2PI
    m2 = 1.0 / (m * m)
    return (1.0 / 12.0 - m2 * (1.0 / 360.0 - m2 * (1.0 / 1260.0
            - m2 * (1.0 / 1680.0 - m2 * (1.0 / 1188.0))))) / m


def log_binom(n, k):
    n = int(n); k = int(k)
    k = min(k, n - k)
    if k <= 0:
        return 0.0
    if n <= 1000:
        return math.log(math.comb(n, k))
    j = n - k
    nf = float(n); kf = float(k); jf = float(j)
    main = kf * math.log(nf / kf) - jf * math.log1p(-kf / nf)
    half = 0.5 * math.log(nf / (2.0 * math.pi * kf * jf))
    corr = _stirlerr(nf) - _stirlerr(kf) - _stirlerr(jf)
    return main + half + corr


def planck_x(x):
    x = float(x)
    return x * x * (x / math.expm1(x))


def sinc(x):
    x = float(x)
    if x == 0.0:
        return 1.0
    return math.sin(x) / x


def drag_time(m, g, k, f):
    m = float(m); g = float(g); k = float(k); f = float(f)
    return math.sqrt(m / (g * k)) * math.atanh(f)


def cbrt_real(x):
    x = float(x)
    if hasattr(math, "cbrt"):
        return math.cbrt(x)
    if x == 0.0:
        return 0.0
    ax = abs(x)
    y = ax ** (1.0 / 3.0)
    y = y - (y - ax / (y * y)) / 3.0
    return math.copysign(y, x)


def log_sinh(x):
    x = float(x)
    if abs(x - _X0F) < 1e-4:
        num, den = x.as_integer_ratio()
        h = ((num << _S) // den - _X0) / _ONE
        return h * (_SQRT2 + h * (-0.5 + h * (_SQRT2 / 3.0 + h * (-5.0 / 12.0))))
    if x > 20.0:
        return x - math.log(2.0) + math.log1p(-math.exp(-2.0 * x))
    s = math.sinh(x)
    if 0.5 < s < 2.0:
        return math.log1p(s - 1.0)
    return math.log(s)


def softplus(x):
    x = float(x)
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    return _TWO_PI * math.sqrt(float(m) / float(k))


def projectile_range(v, theta, g):
    v = float(v); theta = float(theta); g = float(g)
    return v * v * math.sin(2.0 * theta) / g


def orbital_period(a, GM):
    a = float(a); GM = float(GM)
    return _TWO_PI * a * math.sqrt(a / GM)


def kinetic_energy(m, v):
    m = float(m); v = float(v)
    return 0.5 * m * v * v
