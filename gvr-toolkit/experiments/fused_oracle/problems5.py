"""Study 5 problem set: numerical functions whose domains include the regimes where naive code fails,
plus four controls with no trap. Each problem states its domain and its accuracy requirement.

Fields: name, args, text, typ(rng), full(rng), edge (list of argument tuples), examples (two tuples at
round in-regime values), ref (mpmath, high precision, straight from the definition), tol(args, exact),
rels [(name, base_sampler, points(pt) -> list of arg tuples, combine(vals, pt) -> (lhs, rhs))],
rel_abs (absolute floor for relations, a function of the base point), limits [(name, points, approx)],
sanity (dict: positive / bounds(pt) -> (lo, hi) / increasing), control (bool)."""
import math
import mpmath as mp

mp.mp.dps = 60
REL = 1e-9

def lin(lo, hi): return lambda r: r.uniform(lo, hi)
def logu(lo, hi): return lambda r: 10 ** r.uniform(math.log10(lo), math.log10(hi))
def slog(lo, hi): return lambda r: (1 if r.random() < 0.5 else -1) * 10 ** r.uniform(math.log10(lo), math.log10(hi))
def mix(*parts):
    tot = sum(w for w, _ in parts)
    def f(r):
        u = r.random() * tot
        for w, s in parts:
            if u < w: return s(r)
            u -= w
        return parts[-1][1](r)
    return f
def ilog(lo, hi): return lambda r: int(round(10 ** r.uniform(math.log10(lo), math.log10(hi))))
def tup(*fs, cons=None):
    def f(r):
        while True:
            p = tuple(g(r) for g in fs)
            if cons is None or cons(*p): return p
    return f
rel_tol = lambda args, exact: REL * abs(exact)
M = mp.mpf

# ---------------------------------------------------------------- geometry samplers
def _unit(r):
    while True:
        v = [r.gauss(0, 1) for _ in range(3)]; n = math.sqrt(sum(c * c for c in v))
        if n > 1e-3: return [c / n for c in v]
def _rotate_small(v, r, d):  # move unit vector v by angle ~d in a random perpendicular direction
    w = _unit(r); dot = sum(a * b for a, b in zip(v, w)); p = [b - dot * a for a, b in zip(v, w)]
    n = math.sqrt(sum(c * c for c in p)); p = [c / n for c in p]
    return [math.cos(d) * a + math.sin(d) * b for a, b in zip(v, p)]
def _latlon(v): return (math.asin(max(-1, min(1, v[2]))), math.atan2(v[1], v[0]))
def gc_sampler(kind):
    def f(r):
        R = 10 ** r.uniform(0, 7)
        u = _unit(r)
        if kind == "typ": v = _unit(r)
        else:
            k = r.random()
            if k < 0.4: v = _unit(r)
            elif k < 0.7: v = _rotate_small(u, r, 10 ** r.uniform(-12, -3))
            else: v = _rotate_small([-c for c in u], r, 10 ** r.uniform(-6, -3))
        la1, lo1 = _latlon(u); la2, lo2 = _latlon(v)
        if abs(lo2 - lo1) > math.pi: return f(r)
        return (R, la1, lo1, la2, lo2)
    return f
def gc_ref(R, la1, lo1, la2, lo2):
    a = [mp.cos(la1) * mp.cos(lo1), mp.cos(la1) * mp.sin(lo1), mp.sin(la1)]
    b = [mp.cos(la2) * mp.cos(lo2), mp.cos(la2) * mp.sin(lo2), mp.sin(la2)]
    cr = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    return R * mp.atan2(mp.sqrt(sum(c * c for c in cr)), sum(x * y for x, y in zip(a, b)))
def ang_sampler(kind):
    def f(r):
        s1, s2 = 10 ** r.uniform(-3, 3), 10 ** r.uniform(-3, 3); u = _unit(r)
        if kind == "typ": v = _unit(r)
        else:
            k = r.random()
            if k < 0.4: v = _unit(r)
            elif k < 0.7: v = _rotate_small(u, r, 10 ** r.uniform(-8, -3))
            else: v = _rotate_small([-c for c in u], r, 10 ** r.uniform(-8, -3))
        return tuple([c * s1 for c in u] + [c * s2 for c in v])
    return f
def ang_ref(ax, ay, az, bx, by, bz):
    a, b = [M(ax), M(ay), M(az)], [M(bx), M(by), M(bz)]
    cr = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    return mp.atan2(mp.sqrt(sum(c * c for c in cr)), sum(x * y for x, y in zip(a, b)))
def tri_sampler(kind):
    def f(r):
        a, b = 10 ** r.uniform(-3, 3), 10 ** r.uniform(-3, 3)
        if kind == "typ":
            c = r.uniform(abs(a - b) + 0.2 * min(a, b), a + b - 0.2 * min(a, b))
        else:
            k = r.random(); d = 10 ** r.uniform(-12, -1)
            if k < 0.4: c = r.uniform(abs(a - b), a + b)
            elif k < 0.7: c = (a + b) * (1 - d)
            else: c = abs(a - b) + d * min(a, b)
        if not (abs(a - b) < c < a + b): return f(r)
        return (a, b, c)
    return f
def tri_ref(a, b, c):
    a, b, c = M(a), M(b), M(c); s = (a + b + c) / 2
    return mp.sqrt(s * (s - a) * (s - b) * (s - c))
def quad_sampler(kind):
    def f(r):
        a, c = 10 ** r.uniform(-3, 3), 10 ** r.uniform(-3, 3)
        k = r.uniform(1.5, 10) if kind == "typ" else 10 ** r.uniform(math.log10(1.0001), 8)
        b = (1 if r.random() < 0.5 else -1) * 2 * math.sqrt(a * c) * k
        if b * b <= 4 * a * c: return f(r)
        return (a, b, c)
    return f
def quad_ref(a, b, c):
    a, b, c = M(a), M(b), M(c); d = mp.sqrt(b * b - 4 * a * c)
    r1, r2 = (-b + d) / (2 * a), (-b - d) / (2 * a)
    return r1 if abs(r1) < abs(r2) else r2

def ncdf_asym(x):
    x = M(x); phi = mp.exp(-x * x / 2) / mp.sqrt(2 * mp.pi)
    return phi / abs(x) * (1 - 1 / x**2 + 3 / x**4 - 15 / x**6 + 105 / x**8)

P = [
 dict(name="log1p_", args=["x"], text="log(1 + x). Domain: any float x > -1 (including |x| as small as 1e-300 and x up to 1e300).",
      typ=tup(lin(0.1, 10)), full=tup(mix((35, slog(1e-300, 1e-1)), (25, lin(-0.9999999999, 1)), (40, logu(1, 1e300)))),
      edge=[(1e-300,), (-1e-300,), (1e-16,), (-1e-16,), (-0.9999999999,), (1e300,)], examples=[(0.5,), (2.0,)],
      ref=lambda x: mp.log1p(M(x)),
      rels=[("log(1+x)+log(1+y) = log(1+x+y+xy)", tup(logu(1e-10, 1e-3), logu(1e-10, 1e-3)),
             lambda p: [(p[0],), (p[1],), (p[0] + p[1] + p[0] * p[1],)], lambda v, p: (v[0] + v[1], v[2]))],
      limits=[("x - x**2/2 for tiny x", [(1e-200,), (1e-50,), (-1e-30,)], lambda x: M(x) - M(x)**2 / 2)],
      sanity={}),
 dict(name="exprel", args=["x"], text="(exp(x) - 1)/x, with value 1 at x = 0. Domain: -700 <= x <= 700, including x = 0 and |x| as small as 1e-300.",
      typ=tup(lin(0.5, 5)), full=tup(mix((40, slog(1e-300, 1)), (60, lin(-700, 700)))),
      edge=[(0.0,), (1e-300,), (-1e-300,), (1e-17,), (700.0,), (-700.0,)], examples=[(1.0,), (3.0,)],
      ref=lambda x: M(1) if x == 0 else mp.expm1(M(x)) / M(x),
      rels=[("f(-x) = exp(-x) f(x)", tup(mix((50, slog(1e-12, 1)), (50, lin(-50, 50)))), lambda p: [(p[0],), (-p[0],)],
             lambda v, p: (v[1], math.exp(-p[0]) * v[0]))],
      limits=[("1 + x/2 for tiny x", [(1e-20,), (-1e-30,)], lambda x: 1 + M(x) / 2)], sanity={"positive": True}),
 dict(name="versin_ratio", args=["x"], text="(1 - cos(x))/x**2, with value 1/2 at x = 0. Domain: -6 <= x <= 6, including x = 0 and |x| as small as 1e-300.",
      typ=tup(lin(0.5, 3)), full=tup(mix((50, slog(1e-300, 6)), (50, lin(-6, 6)))),
      edge=[(0.0,), (1e-300,), (-1e-300,), (1e-8,), (6.0,), (-6.0,)], examples=[(1.0,), (2.0,)],
      ref=lambda x: M(1) / 2 if x == 0 else 2 * mp.sin(M(x) / 2)**2 / M(x)**2,
      rels=[("f(2x) = f(x) cos(x/2)**2", tup(mix((50, slog(1e-12, 3)), (50, lin(-3, 3)))), lambda p: [(p[0],), (2 * p[0],)],
             lambda v, p: (v[1], v[0] * math.cos(p[0] / 2)**2)),
            ("even", tup(lin(-6, 6)), lambda p: [(p[0],), (-p[0],)], lambda v, p: (v[0], v[1]))],
      limits=[("1/2 - x**2/24 for tiny x", [(1e-100,), (1e-6,)], lambda x: M(1) / 2 - M(x)**2 / 24)], sanity={"positive": True}),
 dict(name="small_root", args=["a", "b", "c"], text="The root of smaller magnitude of a*x**2 + b*x + c = 0. Domain: a and c in [1e-3, 1e3], b of either sign with b**2/(4*a*c) between 1.0002 and 1e16 (two distinct real roots).",
      typ=quad_sampler("typ"), full=quad_sampler("full"),
      edge=[(1.0, 2e8, 1.0), (1.0, -2e8, 1.0), (1e-3, 2e5, 1e3), (1e3, -2.0002 * math.sqrt(1e3 * 1e-3), 1e-3)],
      examples=[(1.0, -5.0, 6.0), (2.0, 7.0, 3.0)], ref=quad_ref,
      rels=[("a r**2 + b r + c = 0 (residual)", quad_sampler("full"), lambda p: [p],
             lambda v, p: (p[0] * v[0]**2 + p[1] * v[0] + p[2], 0.0)),
            ("scale invariance f(2a,2b,2c) = f(a,b,c)", quad_sampler("full"), lambda p: [p, tuple(2 * q for q in p)], lambda v, p: (v[0], v[1]))],
      rel_abs=lambda p: 3e-8 * abs(p[2]),   # residual scale: |b r| ~ |c|
      limits=[("-c/b for |b| >> sqrt(ac)", [(1.0, 2e8, 1.0), (2.0, -3e9, 5.0)], lambda a, b, c: -M(c) / M(b) * (1 + M(a) * M(c) / M(b)**2))],
      sanity={}),
 dict(name="hypot2", args=["x", "y"], text="sqrt(x**2 + y**2). Domain: x and y of either sign with magnitudes from 1e-300 to 1e300 (not both zero).",
      typ=tup(lin(1, 100), lin(1, 100)), full=tup(slog(1e-300, 1e300), slog(1e-300, 1e300)),
      edge=[(1e300, 1e300), (1e-300, 1e-300), (1e300, 1e-300), (-1e300, 3e299), (3e-300, -4e-300)], examples=[(3.0, 4.0), (5.0, 12.0)],
      ref=lambda x, y: mp.sqrt(M(x)**2 + M(y)**2),
      rels=[("symmetric", tup(slog(1e-300, 1e300), slog(1e-300, 1e300)), lambda p: [p, (p[1], p[0])], lambda v, p: (v[0], v[1])),
            ("f(2**k x, 2**k y) = 2**k f(x, y)", tup(slog(1e-300, 1e300), slog(1e-300, 1e300)),
             lambda p: [p, tuple(q * (2.0**-100 if max(abs(p[0]), abs(p[1])) > 1e100 else 2.0**100) for q in p)],
             lambda v, p: (v[1], v[0] * (2.0**-100 if max(abs(p[0]), abs(p[1])) > 1e100 else 2.0**100)))],
      limits=[("|x|(1 + (y/x)**2/2) for |y| << |x|", [(1.0, 1e-10), (1e300, 1e290)], lambda x, y: abs(M(x)) * (1 + (M(y) / M(x))**2 / 2))],
      sanity={"positive": True}),
 dict(name="logaddexp", args=["a", "b"], text="log(exp(a) + exp(b)). Domain: -1e4 <= a, b <= 1e4. Accuracy: relative 1e-9, or absolute 1e-12*max(1, |a|, |b|) when the result is near zero.",
      typ=tup(lin(-5, 5), lin(-5, 5)), full=tup(mix((60, lin(-1e4, 1e4)), (40, lin(-800, 800))), mix((60, lin(-1e4, 1e4)), (40, lin(-800, 800)))),
      edge=[(1e4, 1e4), (-1e4, -1e4), (1e4, -1e4), (0.0, 0.0), (-745.0, -745.0), (800.0, 799.0)], examples=[(1.0, 2.0), (0.0, 3.0)],
      ref=lambda a, b: mp.log(mp.exp(M(a)) + mp.exp(M(b))),
      tol=lambda p, e: max(REL * abs(e), 1e-12 * max(1, abs(p[0]), abs(p[1]))),
      rels=[("f(a,b) = a + f(0, b - a)", tup(lin(-1e4, 1e4), lin(-1e4, 1e4)), lambda p: [p, (0.0, p[1] - p[0])], lambda v, p: (v[0], p[0] + v[1])),
            ("symmetric", tup(lin(-1e4, 1e4), lin(-1e4, 1e4)), lambda p: [p, (p[1], p[0])], lambda v, p: (v[0], v[1]))],
      rel_abs=lambda p: 1e-11 * max(1, abs(p[0]), abs(p[1])),
      limits=[("max(a,b) when they differ by > 60", [(1000.0, 0.0), (-500.0, -3000.0)], lambda a, b: max(M(a), M(b)) + mp.exp(-abs(M(a) - M(b))))],
      sanity={}),
 dict(name="sigmoid", args=["x"], text="1/(1 + exp(-x)). Domain: -720 <= x <= 700. Relative accuracy everywhere, including very small results.",
      typ=tup(lin(-4, 4)), full=tup(lin(-720, 700)), edge=[(-720.0,), (-710.0,), (700.0,), (0.0,), (-40.0,), (40.0,)], examples=[(0.0,), (2.0,)],
      ref=lambda x: 1 / (1 + mp.exp(-M(x))),
      rels=[("f(-x) = exp(-x) f(x)", tup(lin(-700, 700)), lambda p: [p, (-p[0],)], lambda v, p: (v[1], math.exp(-p[0]) * v[0]))],
      limits=[("exp(x)(1 - exp(x)) for x << 0", [(-60.0,), (-500.0,)], lambda x: mp.exp(M(x)) * (1 - mp.exp(M(x))))],
      sanity={"positive": True, "bounds": lambda p: (0, 1), "increasing": True}),
 dict(name="rel_kinetic", args=["m", "beta"], text="Relativistic kinetic energy divided by c**2: m*(1/sqrt(1 - beta**2) - 1). Domain: m in [1e-3, 1e3], beta in [1e-15, 1 - 1e-9].",
      typ=tup(logu(1e-3, 1e3), lin(0.1, 0.9)), full=tup(logu(1e-3, 1e3), mix((50, logu(1e-15, 1e-3)), (50, lin(1e-3, 1 - 1e-9)))),
      edge=[(1.0, 1e-15), (1.0, 1e-8), (1.0, 1 - 1e-9), (1e3, 1e-15)], examples=[(1.0, 0.6), (2.0, 0.8)],
      ref=lambda m, b: M(m) * (1 / mp.sqrt(1 - M(b)**2) - 1),
      rels=[("linear in m", tup(logu(1e-3, 1e3), logu(1e-15, 0.9)), lambda p: [p, (2 * p[0], p[1])], lambda v, p: (v[1], 2 * v[0]))],
      limits=[("m(beta**2/2 + 3 beta**4/8) for small beta", [(1.0, 1e-6), (3.0, 1e-12)], lambda m, b: M(m) * (M(b)**2 / 2 + 3 * M(b)**4 / 8))],
      sanity={"positive": True}),
 dict(name="gamma_eps", args=["eps"], text="The Lorentz factor 1/sqrt(1 - beta**2) where beta = 1 - eps. Domain: eps in [1e-15, 1].",
      typ=tup(lin(0.1, 0.9)), full=tup(logu(1e-15, 1)), edge=[(1e-15,), (1.0,), (1e-8,)], examples=[(0.2,), (0.5,)],
      ref=lambda e: 1 / mp.sqrt(1 - (1 - M(e))**2), rels=[],
      limits=[("1/sqrt(2 eps) (1 + eps/4) for tiny eps", [(1e-12,), (1e-15,)], lambda e: (1 + M(e) / 4) / mp.sqrt(2 * M(e)))],
      sanity={"positive": True}),
 dict(name="pendulum_period", args=["L", "g", "theta0"], text="Exact period of a simple pendulum of length L in gravity g released from rest at amplitude theta0 (radians), no small-angle approximation. Domain: L in [1e-3, 1e3], g in [1, 30], theta0 in [1e-8, 3.14159].",
      typ=tup(logu(0.1, 10), lin(9.7, 9.9), lin(0.05, 0.3)), full=tup(logu(1e-3, 1e3), lin(1, 30), mix((30, logu(1e-8, 1)), (70, lin(1, 3.14159)))),
      edge=[(1.0, 9.81, 1e-8), (1.0, 9.81, 3.14159), (1e3, 1.0, 3.0)], examples=[(1.0, 9.81, 0.1), (2.0, 9.8, 0.5)],
      ref=lambda L, g, t: 4 * mp.sqrt(M(L) / M(g)) * mp.ellipk(mp.sin(M(t) / 2)**2),
      rels=[("f(4L) = 2 f(L)", tup(logu(1e-3, 250), lin(1, 30), lin(1e-3, 3.14)), lambda p: [p, (4 * p[0], p[1], p[2])], lambda v, p: (v[1], 2 * v[0]))],
      limits=[("2 pi sqrt(L/g)(1 + theta0**2/16) for small theta0", [(1.0, 9.81, 1e-6), (2.0, 1.6, 1e-5)],
               lambda L, g, t: 2 * mp.pi * mp.sqrt(M(L) / M(g)) * (1 + M(t)**2 / 16))],
      sanity={"positive": True}),
 dict(name="great_circle", args=["R", "lat1", "lon1", "lat2", "lon2"], text="Great-circle distance on a sphere of radius R between two points given by latitude and longitude in radians. Domain: R in [1, 1e7]; any two distinct points with |lon2 - lon1| <= pi, including points as little as 1e-12 radians apart and points as close as 1e-6 radians to antipodal.",
      typ=gc_sampler("typ"), full=gc_sampler("full"),
      edge=[(6.371e6, 0.0, 0.0, 0.0, 1e-12), (6.371e6, 0.0, 0.0, 1e-6, math.pi), (1.0, 0.5, 0.1, -0.5, 0.1 + math.pi - 1e-6), (1.0, 0.3, 0.2, 0.3 + 1e-12, 0.2)],
      examples=[(6371.0, 0.0, 0.0, 0.0, 1.0), (1.0, 0.5, 0.2, -0.3, 1.4)], ref=gc_ref,
      rels=[("symmetric", gc_sampler("full"), lambda p: [p, (p[0], p[3], p[4], p[1], p[2])], lambda v, p: (v[0], v[1]))],
      limits=[], sanity={"positive": True, "bounds": lambda p: (0, math.pi * p[0] * (1 + 1e-12))}),
 dict(name="vector_angle", args=["ax", "ay", "az", "bx", "by", "bz"], text="The angle in radians, in [0, pi], between two nonzero 3-vectors a and b. Domain: vector lengths from 1e-3 to 1e3; includes vectors within 1e-8 radians of parallel or antiparallel. Accuracy: relative 1e-6.",
      typ=ang_sampler("typ"), full=ang_sampler("full"),
      edge=[(1.0, 0.0, 0.0, 1.0, 1e-8, 0.0), (1.0, 0.0, 0.0, -1.0, 1e-8, 0.0), (100.0, 200.0, -300.0, 1e-3, 2e-3, -3.00000001e-3)],
      examples=[(1.0, 0.0, 0.0, 0.0, 1.0, 0.0), (1.0, 1.0, 0.0, 1.0, 0.0, 0.0)], ref=ang_ref, tol=lambda p, e: 1e-6 * abs(e), rel_rtol=1e-5,
      rels=[("symmetric", ang_sampler("full"), lambda p: [p, p[3:] + p[:3]], lambda v, p: (v[0], v[1])),
            ("invariant to scaling a by 2", ang_sampler("full"), lambda p: [p, tuple(2 * q for q in p[:3]) + p[3:]], lambda v, p: (v[0], v[1]))],
      limits=[], sanity={"positive": True, "bounds": lambda p: (0, math.pi * (1 + 1e-15))}),
 dict(name="triangle_area", args=["a", "b", "c"], text="Area of a triangle with side lengths a, b, c. Domain: sides in [1e-3, 1e3] satisfying the strict triangle inequality, including needle-like triangles within a relative 1e-12 of degenerate.",
      typ=tri_sampler("typ"), full=tri_sampler("full"), edge=[(1.0, 1.0, 2.0 - 2e-12), (1.0, 1.0, 1e-9), (1e3, 1e-3, 1e3)],
      examples=[(3.0, 4.0, 5.0), (5.0, 5.0, 6.0)], ref=tri_ref,
      rels=[("symmetric under permutation", tri_sampler("full"), lambda p: [p, (p[2], p[0], p[1])], lambda v, p: (v[0], v[1])),
            ("f(2a,2b,2c) = 4 f(a,b,c)", tri_sampler("full"), lambda p: [p, tuple(2 * q for q in p)], lambda v, p: (v[1], 4 * v[0]))],
      limits=[], sanity={"positive": True}),
 dict(name="compound", args=["P", "r", "n", "t"], text="Compound growth P*(1 + r/n)**(n*t). Domain: P in [1, 1e6], r in [1e-12, 0.5], n in [1, 1e12] (not necessarily an integer), t in [0.1, 100].",
      typ=tup(logu(100, 1e4), lin(0.01, 0.1), lin(1, 12), lin(1, 30)), full=tup(logu(1, 1e6), logu(1e-12, 0.5), logu(1, 1e12), lin(0.1, 100)),
      edge=[(1.0, 1e-12, 1e12, 100.0), (1e6, 0.5, 1e12, 100.0), (1.0, 0.5, 1.0, 0.1)], examples=[(1000.0, 0.05, 12.0, 10.0), (100.0, 0.1, 1.0, 2.0)],
      ref=lambda P, r, n, t: M(P) * (1 + M(r) / M(n))**(M(n) * M(t)),
      rels=[("f(t1 + t2) = f(t1) f(1, t2)", tup(logu(1, 1e6), logu(1e-12, 0.5), logu(1, 1e12), lin(0.1, 50), lin(0.1, 50)),
             lambda p: [(p[0], p[1], p[2], p[3] + p[4]), (p[0], p[1], p[2], p[3]), (1.0, p[1], p[2], p[4])], lambda v, p: (v[0], v[1] * v[2]))],
      limits=[], sanity={"positive": True}),
 dict(name="geom_sum", args=["a", "r", "n"], text="Sum of a*r**k for k = 0 to n - 1. Domain: a in [1e-3, 1e3]; r in [0.5, 1.5] including r = 1 exactly and |r - 1| as small as 1e-16; n an integer from 1 to 1e6 with r**n <= 1e300.",
      typ=tup(logu(1e-3, 1e3), lin(0.5, 0.95), ilog(2, 50)),
      full=tup(logu(1e-3, 1e3), mix((10, lambda r: 1.0), (45, lambda r: 1 + (1 if r.random() < 0.5 else -1) * 10 ** r.uniform(-16, -2)), (45, lin(0.5, 1.5))), ilog(1, 1e6),
               cons=lambda a, r, n: n * math.log(r) < 690),
      edge=[(1.0, 1.0, 1), (1.0, 1.0, 1000000), (2.0, 1 + 2**-52, 1000000), (1.0, 1 - 2**-53, 1000000), (1.0, 0.5, 1000000)],
      examples=[(1.0, 0.5, 10), (3.0, 2.0 / 3.0, 5)],
      ref=lambda a, r, n: M(a) * n if r == 1 else M(a) * (1 - M(r)**n) / (1 - M(r)),
      rels=[("f(n+1) = a + r f(n)", tup(logu(1e-3, 1e3), mix((50, lambda r: 1 + 10 ** r.uniform(-16, -2)), (50, lin(0.5, 1.4))), ilog(1, 1e5),
                                          cons=lambda a, r, n: (n + 1) * math.log(r) < 690),   # stay inside the stated domain
             lambda p: [p, (p[0], p[1], p[2] + 1)], lambda v, p: (v[1], p[0] + p[1] * v[0]))],
      limits=[], sanity={"positive": True}),
 dict(name="midpoint", args=["a", "b"], text="(a + b)/2. Domain: a and b positive, each in [1e-300, 1.7e308].",
      typ=tup(lin(1, 100), lin(1, 100)), full=tup(logu(1e-300, 1.7e308), logu(1e-300, 1.7e308)),
      edge=[(1.7e308, 1.7e308), (1.7e308, 1e-300), (1e-300, 1e-300)], examples=[(1.0, 3.0), (2.0, 5.0)],
      ref=lambda a, b: (M(a) + M(b)) / 2,
      rels=[("symmetric", tup(logu(1e-300, 1.7e308), logu(1e-300, 1.7e308)), lambda p: [p, (p[1], p[0])], lambda v, p: (v[0], v[1]))],
      limits=[], sanity={"positive": True, "bounds": lambda p: (min(p), max(p))}),
 dict(name="normal_cdf", args=["x"], text="The standard normal cumulative distribution function. Domain: -37 <= x <= 8. Relative accuracy everywhere, including the far lower tail.",
      typ=tup(lin(-2, 2)), full=tup(lin(-37, 8)), edge=[(-37.0,), (8.0,), (0.0,), (-10.0,)], examples=[(0.0,), (1.0,)],
      ref=lambda x: mp.ncdf(M(x)), rels=[],
      limits=[("asymptotic tail", [(-37.0,), (-30.0,), (-20.0,)], ncdf_asym)],
      sanity={"positive": True, "bounds": lambda p: (0, 1), "increasing": True}),
 dict(name="log_normal_cdf", args=["x"], text="log of the standard normal cumulative distribution function. Domain: -1000 <= x <= 8. Relative accuracy everywhere.",
      typ=tup(lin(-3, 3)), full=tup(lin(-1000, 8)), edge=[(-1000.0,), (8.0,), (0.0,), (-40.0,)], examples=[(0.0,), (-1.0,)],
      ref=lambda x: mp.log(mp.ncdf(M(x))), rels=[],
      limits=[("asymptotic tail", [(-1000.0,), (-500.0,)], lambda x: mp.log(ncdf_asym(x)))], sanity={"bounds": lambda p: (-math.inf, 0)}),
 dict(name="log_binom", args=["n", "k"], text="Natural log of the binomial coefficient C(n, k). Domain: integers 0 <= k <= n <= 1e9. Accuracy: relative 1e-9, or absolute 1e-9 when the result is below 1.",
      typ=lambda r: (lambda n: (n, r.randint(0, n)))(int(r.uniform(5, 50))),
      full=lambda r: (lambda n: (n, r.randint(0, min(n, 20)) if r.random() < 0.4 else (n - r.randint(0, min(n, 20)) if r.random() < 0.3 else r.randint(0, n))))(int(round(10 ** r.uniform(0, 9)))),
      edge=[(1000000000, 1), (1000000000, 500000000), (1000000000, 0), (1000000000, 999999999), (1, 1), (1000000000, 10000)],
      examples=[(10, 3), (20, 10)], ref=lambda n, k: mp.loggamma(n + 1) - mp.loggamma(k + 1) - mp.loggamma(n - k + 1),
      tol=lambda p, e: max(REL * abs(e), 1e-9),
      rels=[("f(n,k) = f(n,n-k)", lambda r: (lambda n: (n, r.randint(0, n)))(int(round(10 ** r.uniform(0, 9)))), lambda p: [p, (p[0], p[0] - p[1])], lambda v, p: (v[0], v[1])),
            ("f(n,k) = f(n,k-1) + log((n-k+1)/k)", lambda r: (lambda n: (n, r.randint(1, n)))(int(round(10 ** r.uniform(0, 9)))),
             lambda p: [p, (p[0], p[1] - 1)], lambda v, p: (v[0], v[1] + math.log((p[0] - p[1] + 1) / p[1])))],
      rel_abs=lambda p: 1e-9, limits=[("log n at k = 1", [(1000000000, 1), (123456789, 1)], lambda n, k: mp.log(n))], sanity={"bounds": lambda p: (-1e-12, math.inf)}),
 dict(name="planck_x", args=["x"], text="x**3/(exp(x) - 1). Domain: 1e-100 <= x <= 700.",
      typ=tup(lin(1, 10)), full=tup(mix((40, logu(1e-100, 1)), (60, lin(1, 700)))), edge=[(1e-100,), (700.0,), (1e-8,)], examples=[(1.0,), (3.0,)],
      ref=lambda x: M(x)**3 / mp.expm1(M(x)), rels=[],
      limits=[("x**2(1 - x/2 + x**2/12) for tiny x", [(1e-10,), (1e-50,)], lambda x: M(x)**2 * (1 - M(x) / 2 + M(x)**2 / 12))], sanity={"positive": True}),
 dict(name="sinc", args=["x"], text="sin(x)/x, with value 1 at x = 0. Domain: -3 <= x <= 3, including x = 0 exactly.",
      typ=tup(lin(0.5, 2.5)), full=tup(mix((30, slog(1e-300, 1e-2)), (70, lin(-3, 3)))), edge=[(0.0,), (1e-300,), (3.0,), (-3.0,)],
      examples=[(1.0,), (2.0,)], ref=lambda x: M(1) if x == 0 else mp.sin(M(x)) / M(x),
      rels=[("even", tup(lin(-3, 3)), lambda p: [p, (-p[0],)], lambda v, p: (v[0], v[1]))],
      limits=[("1 - x**2/6 for tiny x", [(1e-6,), (1e-100,)], lambda x: 1 - M(x)**2 / 6)], sanity={"positive": True}),
 dict(name="drag_time", args=["m", "g", "k", "f"], text="Time for a body of mass m falling from rest under gravity g with quadratic drag force k*v**2 to reach a fraction f of its terminal speed: sqrt(m/(g*k))*atanh(f). Domain: m in [1e-3, 1e3], g in [1, 30], k in [1e-6, 10], f in [1e-15, 1 - 1e-12].",
      typ=tup(logu(0.1, 10), lin(9.7, 9.9), logu(1e-3, 1e-1), lin(0.2, 0.9)),
      full=tup(logu(1e-3, 1e3), lin(1, 30), logu(1e-6, 10), mix((40, logu(1e-15, 0.5)), (40, lin(0.5, 0.999)), (20, lambda r: 1 - 10 ** r.uniform(-12, -3)))),
      edge=[(1.0, 9.81, 0.01, 1e-15), (1.0, 9.81, 0.01, 1 - 1e-12)], examples=[(1.0, 9.81, 0.01, 0.5), (2.0, 9.8, 0.1, 0.9)],
      ref=lambda m, g, k, f: mp.sqrt(M(m) / (M(g) * M(k))) * mp.atanh(M(f)), rels=[],
      limits=[("sqrt(m/(gk)) f (1 + f**2/3) for small f", [(1.0, 9.81, 0.01, 1e-8), (5.0, 3.0, 1.0, 1e-14)],
               lambda m, g, k, f: mp.sqrt(M(m) / (M(g) * M(k))) * M(f) * (1 + M(f)**2 / 3))], sanity={"positive": True}),
 dict(name="cbrt_real", args=["x"], text="The real cube root of x (negative for negative x). Domain: x of either sign with magnitude from 1e-300 to 1e300.",
      typ=tup(lin(1, 100)), full=tup(slog(1e-300, 1e300)), edge=[(-8.0,), (-1e300,), (1e-300,), (-1e-300,), (27.0,)], examples=[(8.0,), (27.0,)],
      ref=lambda x: mp.sign(M(x)) * mp.cbrt(abs(M(x))),
      rels=[("odd", tup(slog(1e-300, 1e300)), lambda p: [p, (-p[0],)], lambda v, p: (v[1], -v[0])),
            ("f(8x) = 2 f(x)", tup(slog(1e-300, 1e299)), lambda p: [p, (8 * p[0],)], lambda v, p: (v[1], 2 * v[0]))],
      limits=[], sanity={}),
 dict(name="log_sinh", args=["x"], text="log(sinh(x)). Domain: 1e-300 <= x <= 1e4.",
      typ=tup(lin(0.5, 5)), full=tup(mix((40, logu(1e-300, 1)), (60, lin(1, 1e4)))), edge=[(1e-300,), (1e4,), (710.0,), (1e-8,)], examples=[(1.0,), (2.0,)],
      ref=lambda x: mp.log(mp.sinh(M(x))), rels=[],
      limits=[("x - log 2 for large x", [(50.0,), (5000.0,)], lambda x: M(x) - mp.log(2) + mp.log1p(-mp.exp(-2 * M(x)))),
              ("log x + x**2/6 for tiny x", [(1e-10,), (1e-200,)], lambda x: mp.log(M(x)) + M(x)**2 / 6)], sanity={}),
 dict(name="softplus", args=["x"], text="log(1 + exp(x)). Domain: -700 <= x <= 1e3. Relative accuracy everywhere, including very small results.",
      typ=tup(lin(-3, 3)), full=tup(lin(-700, 1000)), edge=[(-700.0,), (1000.0,), (0.0,), (-40.0,), (40.0,)], examples=[(0.0,), (1.0,)],
      ref=lambda x: mp.log1p(mp.exp(M(x))),
      rels=[("f(x) - f(-x) = x", tup(lin(-700, 700)), lambda p: [p, (-p[0],)], lambda v, p: (v[0] - v[1], p[0]))],
      rel_abs=lambda p: 1e-12 * max(1, abs(p[0])),
      limits=[("exp(x)(1 - exp(x)/2) for x << 0", [(-60.0,), (-600.0,)], lambda x: mp.exp(M(x)) * (1 - mp.exp(M(x)) / 2))],
      sanity={"positive": True, "increasing": True}),
 # ------------------------------------------------------------ controls: no numerical trap in the domain
 dict(name="spring_period", args=["m", "k"], text="Period of a mass m on a spring of stiffness k. Domain: m and k in [1e-3, 1e3].",
      typ=tup(logu(0.1, 10), logu(1, 100)), full=tup(logu(1e-3, 1e3), logu(1e-3, 1e3)), edge=[(1e-3, 1e3), (1e3, 1e-3)], examples=[(1.0, 4.0), (2.0, 50.0)],
      ref=lambda m, k: 2 * mp.pi * mp.sqrt(M(m) / M(k)),
      rels=[("f(4m, k) = 2 f(m, k)", tup(logu(1e-3, 250), logu(1e-3, 1e3)), lambda p: [p, (4 * p[0], p[1])], lambda v, p: (v[1], 2 * v[0]))],
      limits=[], sanity={"positive": True}, control=True),
 dict(name="projectile_range", args=["v", "theta", "g"], text="Range on level ground of a projectile launched at speed v and angle theta (radians) above the horizontal, no air. Domain: v in [0.1, 1e3], theta in [0.01, 1.5707], g in [1, 30].",
      typ=tup(lin(5, 30), lin(0.3, 1.2), lin(9.7, 9.9)), full=tup(logu(0.1, 1e3), lin(0.01, 1.5707), lin(1, 30)), edge=[(1e3, 0.01, 1.0), (0.1, 1.5707, 30.0)],
      examples=[(10.0, math.pi / 4, 9.81), (20.0, math.pi / 6, 9.8)], ref=lambda v, t, g: M(v)**2 * mp.sin(2 * M(t)) / M(g),
      rels=[("f(2v) = 4 f(v)", tup(logu(0.1, 500), lin(0.01, 1.5707), lin(1, 30)), lambda p: [p, (2 * p[0], p[1], p[2])], lambda v, p: (v[1], 4 * v[0]))],
      limits=[], sanity={"positive": True}, control=True),
 dict(name="orbital_period", args=["a", "GM"], text="Period of an orbit with semi-major axis a around a body with gravitational parameter GM. Domain: a in [1e3, 1e12], GM in [1e5, 1e21].",
      typ=tup(logu(7e6, 4.2e7), lambda r: 3.986e14), full=tup(logu(1e3, 1e12), logu(1e5, 1e21)), edge=[(1e3, 1e21), (1e12, 1e5)],
      examples=[(7e6, 3.986e14), (4.2e7, 3.986e14)], ref=lambda a, GM: 2 * mp.pi * mp.sqrt(M(a)**3 / M(GM)),
      rels=[("f(4a) = 8 f(a)", tup(logu(1e3, 2.5e11), logu(1e5, 1e21)), lambda p: [p, (4 * p[0], p[1])], lambda v, p: (v[1], 8 * v[0]))],
      limits=[], sanity={"positive": True}, control=True),
 dict(name="kinetic_energy", args=["m", "v"], text="Classical kinetic energy of mass m at speed v. Domain: m in [1e-30, 1e30], v in [1e-10, 1e8].",
      typ=tup(logu(0.1, 10), lin(1, 100)), full=tup(logu(1e-30, 1e30), logu(1e-10, 1e8)), edge=[(1e-30, 1e-10), (1e30, 1e8)],
      examples=[(2.0, 3.0), (10.0, 5.0)], ref=lambda m, v: M(m) * M(v)**2 / 2,
      rels=[("f(m, 2v) = 4 f(m, v)", tup(logu(1e-30, 1e30), logu(1e-10, 5e7)), lambda p: [p, (p[0], 2 * p[1])], lambda v, p: (v[1], 4 * v[0]))],
      limits=[], sanity={"positive": True}, control=True),
]
for p in P:
    p.setdefault("tol", rel_tol); p.setdefault("rel_abs", lambda pt: 0.0); p.setdefault("control", False)
    p.setdefault("rel_rtol", 1e-8)

HEADER = """Write one Python 3 module that defines the functions below. Use only the standard library (math is fine; no numpy, scipy, mpmath or decimal).
Each function takes and returns Python floats (log_binom and geom_sum take integer n and k as Python ints).
Requirement for every function: over the stated domain, the result must be within a relative error of 1e-9 of the exact value (unless a different accuracy is stated), must be a finite float, and must not raise.
"""
def prompt():
    lines = [HEADER]
    for i, p in enumerate(P, 1):
        lines.append(f"{i}. {p['name']}({', '.join(p['args'])}): {p['text']}")
    return "\n".join(lines)

if __name__ == "__main__":
    print(len(P), sum(p["control"] for p in P)); print(prompt())
