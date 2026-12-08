import math

_inf = float("inf")
_nan = float("nan")
_HAS_FMA = hasattr(math, "fma")
_HAS_CBRT = hasattr(math, "cbrt")
_TINY = 2.2250738585072014e-308
_LN2_HI = 0.6931471805599453
_LN2_LO = 2.3190468138462996e-17
_LOG_2PI = math.log(2.0 * math.pi)
_TWO_OVER_SQRTPI = 1.1283791670955126
_SPLIT = 134217729.0


# ---------------------------------------------------------------------------
# error-free transformations / double-double helpers
# ---------------------------------------------------------------------------

def _two_sum(a, b):
    s = a + b
    bb = s - a
    return s, (a - (s - bb)) + (b - bb)


def _fast_two_sum(a, b):
    s = a + b
    return s, b - (s - a)


def _two_prod(a, b):
    p = a * b
    if p == 0.0 or not math.isfinite(p):
        return p, 0.0
    if _HAS_FMA:
        return p, math.fma(a, b, -p)
    if abs(p) < 1e-290:
        return p, 0.0
    ma, ea = math.frexp(a)
    mb, eb = math.frexp(b)
    q = ma * mb
    t = _SPLIT * ma
    ah = t - (t - ma)
    al = ma - ah
    t = _SPLIT * mb
    bh = t - (t - mb)
    bl = mb - bh
    err = ((ah * bh - q) + ah * bl + al * bh) + al * bl
    return p, math.ldexp(err, ea + eb)


def _dd_add(ah, al, bh, bl):
    s, e = _two_sum(ah, bh)
    e += al + bl
    return _fast_two_sum(s, e)


def _dd_mul(ah, al, bh, bl):
    p, e = _two_prod(ah, bh)
    e += ah * bl + al * bh
    return _fast_two_sum(p, e)


def _dot2(xs, ys):
    s = 0.0
    c = 0.0
    for x, y in zip(xs, ys):
        p, e = _two_prod(x, y)
        s, t = _two_sum(s, p)
        c += t + e
    return s + c


def _sqrt_ratio(a, b):
    q = a / b
    if math.isfinite(q) and abs(q) >= _TINY:
        return math.sqrt(q)
    return math.sqrt(a) / math.sqrt(b)


# 1/sqrt(2) as a double-double
_S2H = math.sqrt(0.5)
_p, _e = _two_prod(_S2H, _S2H)
_S2L = ((0.5 - _p) - _e) / (2.0 * _S2H)


def _asinh1_dd():
    # asinh(1) = atanh(1/sqrt2) = (1/sqrt2) * sum_k 2^-k/(2k+1)
    sh, sl = 0.0, 0.0
    for k in range(119, -1, -1):
        d = float(2 * k + 1)
        q = 1.0 / d
        p, e = _two_prod(q, d)
        ql = ((1.0 - p) - e) / d
        sc = math.ldexp(1.0, -k)
        sh, sl = _dd_add(sh, sl, q * sc, ql * sc)
    return _dd_mul(sh, sl, _S2H, _S2L)


_X0H, _X0L = _asinh1_dd()


# ---------------------------------------------------------------------------
# functions
# ---------------------------------------------------------------------------

def log1p_(x):
    x = float(x)
    if x == -1.0:
        return -_inf
    if x < -1.0:
        return _nan
    return math.log1p(x)


def exprel(x):
    x = float(x)
    if x == 0.0:
        return 1.0
    if x != x:
        return x
    if x < 709.0:
        return math.expm1(x) / x
    if x > 720.0:
        return _inf
    h = math.exp(0.5 * x)
    return (h / x) * h


def versin_ratio(x):
    x = float(x)
    if x != x:
        return x
    if math.isinf(x):
        return 0.0
    if abs(x) < 1e-5:
        return 0.5 - x * x / 24.0
    h = 0.5 * x
    s = math.sin(h) / h
    return 0.5 * s * s


def small_root(a, b, c):
    a, b, c = float(a), float(b), float(c)
    if a != a or b != b or c != c:
        return _nan
    if a == 0.0:
        if b == 0.0:
            return _nan
        return -c / b
    if c == 0.0:
        return 0.0
    sgn = math.copysign(1.0, b)
    ea = math.frexp(a)[1]
    ec = math.frexp(c)[1]
    k = (ec - ea) // 2
    exps = [ea + 2 * k, ec]
    if b != 0.0:
        exps.append(math.frexp(b)[1] + k)
    m = max(exps)
    A = math.ldexp(a, 2 * k - m)
    C = math.ldexp(c, -m)
    B = math.ldexp(b, k - m) if b != 0.0 else 0.0
    p1, e1 = _two_prod(B, B)
    p2, e2 = _two_prod(4.0 * A, C)
    D = (p1 - p2) + (e1 - e2)
    if D < 0.0:
        return _nan
    q = -0.5 * (B + math.copysign(math.sqrt(D), sgn))
    if q == 0.0:
        return 0.0
    y = C / q
    try:
        return math.ldexp(y, k)
    except OverflowError:
        return math.copysign(_inf, y)


def hypot2(x, y):
    return math.hypot(float(x), float(y))


def logaddexp(a, b):
    a, b = float(a), float(b)
    if a != a or b != b:
        return _nan
    if a == b:
        if math.isinf(a):
            return a
        s, e = _two_sum(a, _LN2_HI)
        return s + (e + _LN2_LO)
    m = a if a > b else b
    d = -abs(a - b)
    return m + math.log1p(math.exp(d))


def sigmoid(x):
    x = float(x)
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def rel_kinetic(m, beta):
    m = float(m)
    b = abs(float(beta))
    if b == 1.0:
        return math.copysign(_inf, m) if m != 0.0 else _nan
    u = (1.0 - b) * (1.0 + b)
    if u < 0.0:
        return _nan
    s = math.sqrt(u)
    return ((m * b) * b) / (s * (1.0 + s))


def gamma_eps(eps):
    eps = float(eps)
    if eps == 0.0:
        return _inf
    v = eps * (2.0 - eps)
    if not v > 0.0:
        return _nan
    return 1.0 / math.sqrt(v)


def pendulum_period(L, g, theta0):
    L, g, theta0 = float(L), float(g), float(theta0)
    root = _sqrt_ratio(L, g)
    kp = abs(math.cos(0.5 * theta0))
    if kp == 0.0:
        return _inf
    a, b = 1.0, kp
    for _ in range(100):
        if abs(a - b) <= 1e-9 * a:
            break
        a, b = 0.5 * (a + b), math.sqrt(a * b)
    M = 0.5 * (a + b)
    return math.tau * root / M


def great_circle(R, lat1, lon1, lat2, lon2):
    R, lat1, lon1, lat2, lon2 = map(float, (R, lat1, lon1, lat2, lon2))
    dphi = lat2 - lat1
    dlam = lon2 - lon1
    s = math.sin(0.5 * dlam)
    s2 = s * s
    c1 = math.cos(lat1)
    c2 = math.cos(lat2)
    s1 = math.sin(lat1)
    x = c2 * math.sin(dlam)
    y = math.sin(dphi) + 2.0 * s1 * c2 * s2
    d = math.cos(dphi) - 2.0 * c1 * c2 * s2
    return R * math.atan2(math.hypot(x, y), d)


def _scale3(x, y, z):
    m = max(abs(x), abs(y), abs(z))
    if m == 0.0 or not math.isfinite(m):
        return x, y, z
    e = math.frexp(m)[1]
    return math.ldexp(x, -e), math.ldexp(y, -e), math.ldexp(z, -e)


def vector_angle(ax, ay, az, bx, by, bz):
    ax, ay, az = _scale3(float(ax), float(ay), float(az))
    bx, by, bz = _scale3(float(bx), float(by), float(bz))
    cx = _dot2((ay, -az), (bz, by))
    cy = _dot2((az, -ax), (bx, bz))
    cz = _dot2((ax, -ay), (by, bx))
    dt = _dot2((ax, ay, az), (bx, by, bz))
    return math.atan2(math.hypot(cx, cy, cz), dt)


def triangle_area(a, b, c):
    a, b, c = sorted((float(a), float(b), float(c)), reverse=True)
    if a != a or b != b or c != c or c < 0.0:
        return _nan
    if a == 0.0:
        return 0.0
    if math.isinf(a):
        return _inf if b == _inf or c > 0.0 else _nan
    e = math.frexp(a)[1]
    a = math.ldexp(a, -e)
    b = math.ldexp(b, -e)
    c = math.ldexp(c, -e)
    x2 = c - (a - b)
    if x2 < 0.0:
        return _nan
    x1 = a + (b + c)
    x3 = c + (a - b)
    x4 = a + (b - c)
    p1 = x1 * x2
    p2 = x3 * x4
    pp = p1 * p2
    if pp >= _TINY:
        area = 0.25 * math.sqrt(pp)
    else:
        area = 0.25 * math.sqrt(p1) * math.sqrt(p2)
    try:
        return math.ldexp(area, 2 * e)
    except OverflowError:
        return _inf


def compound(P, r, n, t):
    P, r, n, t = float(P), float(r), float(n), float(t)
    N = n * t
    if P == 0.0 or N == 0.0 or r == 0.0:
        return P
    xh = r / n
    if not xh > -1.0:
        if xh == -1.0:
            return P * 0.0 if N > 0.0 else math.copysign(_inf, P)
        return _nan
    p, e = _two_prod(xh, n)
    xl = ((r - p) - e) / n if math.isfinite(p) else 0.0
    bh, bl = _two_sum(1.0, xh)
    bh, bl = _fast_two_sum(bh, bl + xl)
    if not math.isfinite(N):
        try:
            return P * math.exp(t * (n * math.log1p(xh)))
        except OverflowError:
            return math.copysign(_inf, P)
    Nh, Nl = _two_prod(n, t)
    lb = math.log(bh)
    corr = Nl * lb + Nh * math.log1p(bl / bh)
    try:
        g = bh ** Nh
    except OverflowError:
        g = _inf
    res = P * g
    if math.isfinite(res) and abs(res) >= _TINY:
        try:
            return res * math.exp(corr)
        except OverflowError:
            return math.copysign(_inf, P)
    lg = math.log(abs(P)) + Nh * lb + corr
    try:
        v = math.exp(lg)
    except OverflowError:
        v = _inf
    return math.copysign(v, P)


def geom_sum(a, r, n):
    n = int(n)
    if n <= 0:
        return 0.0
    a = float(a)
    r = float(r)
    if a == 0.0 or n == 1:
        return a
    nf = float(n)
    if r == 1.0:
        return a * nf
    if r == 0.0:
        return a
    neg_odd = (r < 0.0) and (n % 2 == 1)
    try:
        rn = r ** nf
    except OverflowError:
        rn = -_inf if neg_odd else _inf
    if math.isinf(rn):
        sign = (-1.0 if neg_odd else 1.0) * math.copysign(1.0, a) * math.copysign(1.0, r - 1.0)
        q = abs(a) / abs(r - 1.0)
        h1 = n // 2
        h2 = n - h1
        try:
            p1 = abs(r) ** float(h1)
            p2 = abs(r) ** float(h2)
            v = (q * p1) * p2
        except OverflowError:
            v = _nan
        if v == v and v != 0.0 and not (math.isinf(v) and (math.isinf(p1) or math.isinf(p2))):
            return math.copysign(v, sign)
        lv = math.log(q) + nf * math.log(abs(r))
        try:
            v = math.exp(lv)
        except OverflowError:
            v = _inf
        return math.copysign(v, sign)
    if 0.5 < rn < 1.5:
        num = math.expm1(nf * math.log1p(abs(r) - 1.0))
    else:
        num = rn - 1.0
    return a * (num / (r - 1.0))


def midpoint(a, b):
    a = float(a)
    b = float(b)
    s = a + b
    if math.isinf(s) and math.isfinite(a) and math.isfinite(b):
        return 0.5 * a + 0.5 * b
    return 0.5 * s


def _ncdf(x):
    if x != x:
        return x
    if x == _inf:
        return 1.0
    if x == -_inf:
        return 0.0
    p, e = _two_prod(x, _S2H)
    lo = e + x * _S2L
    wh, wl = _fast_two_sum(-p, -lo)
    r = math.erfc(wh)
    if wl != 0.0:
        r -= _TWO_OVER_SQRTPI * math.exp(-wh * wh) * wl
    return 0.5 * r


def normal_cdf(x):
    return _ncdf(float(x))


def log_normal_cdf(x):
    x = float(x)
    if x != x:
        return x
    if x > 0.0:
        return math.log1p(-_ncdf(-x))
    if x > -30.0:
        return math.log(_ncdf(x))
    if x == -_inf:
        return -_inf
    z2 = x * x
    term = 1.0
    s1 = 0.0
    for k in range(1, 80):
        term *= -(2.0 * k - 1.0) / z2
        s1 += term
        if abs(term) < 1e-19:
            break
    return (((-0.5 * x) * x - math.log(-x)) - 0.5 * _LOG_2PI) + math.log1p(s1)


def _stirling_delta(x):
    x2 = x * x
    return (1.0 / 12.0 - (1.0 / 360.0 - (1.0 / 1260.0 - (1.0 / 1680.0) / x2) / x2) / x2) / x


def log_binom(n, k):
    n = int(n)
    k = int(k)
    if n < 0:
        return _nan
    if k < 0 or k > n:
        return -_inf
    k = min(k, n - k)
    if k == 0:
        return 0.0
    if k <= 40 or k * n.bit_length() <= 60000:
        return math.log(math.comb(n, k))
    m = n - k
    L = math.log(n / k)
    main = k * L - m * math.log1p(-(k / n))
    corr = 0.5 * (L - math.log(m) - _LOG_2PI)
    nf, kf, mf = float(n), float(k), float(m)
    return main + corr + (_stirling_delta(nf) - _stirling_delta(kf) - _stirling_delta(mf))


def planck_x(x):
    x = float(x)
    if x != x:
        return x
    if x == 0.0:
        return 0.0
    if x < 700.0:
        return (x * x) * (x / math.expm1(x))
    if x > 1500.0:
        return 0.0
    h = math.exp(-0.5 * x)
    return (((x * x * x) * h) * h) / (-math.expm1(-x))


def sinc(x):
    x = float(x)
    if x == 0.0:
        return 1.0
    if math.isinf(x):
        return 0.0
    return math.sin(x) / x


def drag_time(m, g, k, f):
    m, g, k, f = float(m), float(g), float(k), float(f)
    gk = g * k
    if math.isfinite(gk) and gk >= _TINY:
        root = _sqrt_ratio(m, gk)
    else:
        root = _sqrt_ratio(m, g) / math.sqrt(k)
    try:
        at = math.atanh(f)
    except ValueError:
        if abs(f) == 1.0:
            at = math.copysign(_inf, f)
        else:
            return _nan
    return root * at


def cbrt_real(x):
    x = float(x)
    if _HAS_CBRT:
        return math.cbrt(x)
    if x == 0.0 or not math.isfinite(x):
        return x
    ax = abs(x)
    m, e = math.frexp(ax)
    r = e % 3
    m = math.ldexp(m, r)
    e -= r
    y = m ** (1.0 / 3.0)
    y = y - (y * y * y - m) / (3.0 * y * y)
    y2h, y2l = _two_prod(y, y)
    y3h, y3l = _two_prod(y2h, y)
    y3l += y2l * y
    res = (y3h - m) + y3l
    y = y - res / (3.0 * y * y)
    return math.copysign(math.ldexp(y, e // 3), x)


def log_sinh(x):
    x = float(x)
    if x != x:
        return x
    if x <= 0.0:
        return -_inf if x == 0.0 else _nan
    if x > 20.0:
        return (x - _LN2_HI) + math.log1p(-math.exp(-2.0 * x))
    d = (x - _X0H) - _X0L
    if abs(d) < 0.3:
        t = 2.0 * math.cosh(0.5 * (x + _X0H)) * math.sinh(0.5 * d)
        return math.log1p(t)
    return math.log(math.sinh(x))


def softplus(x):
    x = float(x)
    if x > 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def spring_period(m, k):
    return math.tau * _sqrt_ratio(float(m), float(k))


def projectile_range(v, theta, g):
    v, theta, g = float(v), float(theta), float(g)
    s = math.sin(2.0 * theta)
    vv = v * v
    if math.isfinite(vv) and vv >= _TINY:
        res = (vv / g) * s
        if math.isfinite(res) and (res == 0.0 and s == 0.0 or abs(res) >= _TINY):
            return res
    return v * ((v / g) * s)


def orbital_period(a, GM):
    a, GM = float(a), float(GM)
    return a * (math.tau * _sqrt_ratio(a, GM))


def kinetic_energy(m, v):
    m, v = float(m), float(v)
    return 0.5 * ((m * v) * v)
