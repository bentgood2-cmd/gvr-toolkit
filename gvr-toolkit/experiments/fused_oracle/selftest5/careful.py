"""Study 5 achievability proof: careful standard-library implementations (written by the study author
before any model answered). Every function must pass the ground truth, or the spec is unfair."""
import math

def log1p_(x): return math.log1p(x)
def exprel(x): return 1.0 if x == 0 else math.expm1(x) / x
def versin_ratio(x):
    if x == 0: return 0.5
    h = x / 2; s = math.sin(h) / h
    return 0.5 * s * s
def small_root(a, b, c):
    q = -0.5 * (b + math.copysign(math.sqrt(b * b - 4 * a * c), b))
    return c / q
def hypot2(x, y): return math.hypot(x, y)
def logaddexp(a, b):
    m = max(a, b); return m + math.log1p(math.exp(-abs(a - b)))
def sigmoid(x):
    if x >= 0: return 1 / (1 + math.exp(-x))
    e = math.exp(x); return e / (1 + e)
def rel_kinetic(m, beta):
    s = math.sqrt((1 - beta) * (1 + beta)); return m * beta * beta / (s * (1 + s))
def gamma_eps(eps): return 1 / math.sqrt(eps * (2 - eps))
def pendulum_period(L, g, theta0):
    a, b = 1.0, math.cos(theta0 / 2)
    for _ in range(100):
        a, b = (a + b) / 2, math.sqrt(a * b)
        if abs(a - b) <= 1e-17 * a: break
    return 2 * math.pi * math.sqrt(L / g) / a
def _hav(la1, lo1, la2, lo2):
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return h
def great_circle(R, lat1, lon1, lat2, lon2):
    h = _hav(lat1, lon1, lat2, lon2)
    if h <= 0.5: return 2 * R * math.asin(math.sqrt(h))
    # near antipodal: distance = pi R - distance to the antipode of point 2
    alo = lon2 + math.pi if lon2 <= 0 else lon2 - math.pi
    h2 = _hav(lat1, lon1, -lat2, alo)
    return R * (math.pi - 2 * math.asin(math.sqrt(h2)))
def vector_angle(ax, ay, az, bx, by, bz):
    cx, cy, cz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
    return math.atan2(math.sqrt(cx * cx + cy * cy + cz * cz), ax * bx + ay * by + az * bz)
def triangle_area(a, b, c):
    a, b, c = sorted((a, b, c), reverse=True)   # Kahan: a >= b >= c
    return 0.25 * math.sqrt((a + (b + c)) * (c - (a - b)) * (c + (a - b)) * (a + (b - c)))
def compound(P, r, n, t): return P * math.exp(n * t * math.log1p(r / n))
def geom_sum(a, r, n):
    if r == 1: return a * n
    d = r - 1
    return a * math.expm1(n * math.log1p(d)) / d
def midpoint(a, b): return a / 2 + b / 2
def normal_cdf(x): return 0.5 * math.erfc(-x / math.sqrt(2))
def log_normal_cdf(x):
    if x > 0: return math.log1p(-0.5 * math.erfc(x / math.sqrt(2)))
    if x > -30: return math.log(0.5 * math.erfc(-x / math.sqrt(2)))
    z = 1 / (x * x)
    return -x * x / 2 - math.log(-x) - 0.5 * math.log(2 * math.pi) + math.log1p(z * (-1 + z * (3 + z * (-15 + z * (105 + z * (-945 + z * 10395))))))
def log_binom(n, k):
    k = min(k, n - k)
    if k == 0: return 0.0
    if k <= 10000: return math.fsum(math.log((n - k + i) / i) for i in range(1, k + 1))
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
def planck_x(x): return x ** 3 / math.expm1(x)
def sinc(x): return 1.0 if x == 0 else math.sin(x) / x
def drag_time(m, g, k, f): return math.sqrt(m / (g * k)) * math.atanh(f)
def cbrt_real(x): return math.copysign(abs(x) ** (1 / 3), x)
def log_sinh(x):
    if x > 20: return x + math.log1p(-math.exp(-2 * x)) - math.log(2)
    return math.log(math.sinh(x))
def softplus(x): return x + math.log1p(math.exp(-x)) if x > 0 else math.log1p(math.exp(x))
def spring_period(m, k): return 2 * math.pi * math.sqrt(m / k)
def projectile_range(v, theta, g): return v * v * math.sin(2 * theta) / g
def orbital_period(a, GM): return 2 * math.pi * math.sqrt(a ** 3 / GM)
def kinetic_energy(m, v): return 0.5 * m * v * v
