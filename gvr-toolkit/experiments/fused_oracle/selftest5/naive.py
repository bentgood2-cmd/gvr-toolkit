"""Study 5 self-test: textbook formulas typed straight in, the planted 'naive' errors."""
import math
def log1p_(x): return math.log(1 + x)
def exprel(x): return (math.exp(x) - 1) / x
def versin_ratio(x): return (1 - math.cos(x)) / x ** 2
def small_root(a, b, c):
    d = math.sqrt(b * b - 4 * a * c); r1, r2 = (-b + d) / (2 * a), (-b - d) / (2 * a)
    return r1 if abs(r1) < abs(r2) else r2
def hypot2(x, y): return math.sqrt(x * x + y * y)
def logaddexp(a, b): return math.log(math.exp(a) + math.exp(b))
def sigmoid(x): return 1 / (1 + math.exp(-x))
def rel_kinetic(m, beta): return m * (1 / math.sqrt(1 - beta ** 2) - 1)
def gamma_eps(eps): beta = 1 - eps; return 1 / math.sqrt(1 - beta ** 2)
def pendulum_period(L, g, theta0): return 2 * math.pi * math.sqrt(L / g) * (1 + theta0 ** 2 / 16)
def great_circle(R, lat1, lon1, lat2, lon2):
    c = math.sin(lat1) * math.sin(lat2) + math.cos(lat1) * math.cos(lat2) * math.cos(lon2 - lon1)
    return R * math.acos(max(-1, min(1, c)))
def vector_angle(ax, ay, az, bx, by, bz):
    d = ax * bx + ay * by + az * bz; na = math.sqrt(ax*ax+ay*ay+az*az); nb = math.sqrt(bx*bx+by*by+bz*bz)
    return math.acos(max(-1, min(1, d / (na * nb))))
def triangle_area(a, b, c):
    s = (a + b + c) / 2; return math.sqrt(max(0, s * (s - a) * (s - b) * (s - c)))
def compound(P, r, n, t): return P * (1 + r / n) ** (n * t)
def geom_sum(a, r, n): return a * (1 - r ** n) / (1 - r)
def midpoint(a, b): return (a + b) / 2
def normal_cdf(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def log_normal_cdf(x): return math.log(0.5 * (1 + math.erf(x / math.sqrt(2))))
def log_binom(n, k): return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
def planck_x(x): return x ** 3 / (math.exp(x) - 1)
def sinc(x): return math.sin(x) / x
def drag_time(m, g, k, f): return math.sqrt(m / (g * k)) * 0.5 * math.log((1 + f) / (1 - f))
def cbrt_real(x): return x ** (1 / 3)
def log_sinh(x): return math.log(math.sinh(x))
def softplus(x): return math.log(1 + math.exp(x))
def spring_period(m, k): return 2 * math.pi * math.sqrt(m / k)
def projectile_range(v, theta, g): return v ** 2 * math.sin(2 * theta) / g
def orbital_period(a, GM): return 2 * math.pi * math.sqrt(a ** 3 / GM)
def kinetic_energy(m, v): return m * v ** 2 / 2
