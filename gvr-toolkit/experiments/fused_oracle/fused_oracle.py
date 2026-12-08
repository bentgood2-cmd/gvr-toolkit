"""THROWAWAY SPIKE: does a fused code/maths/physics oracle catch more than any one check?

Four independent kinds of check, each with a different blind spot:
  symbolic  - sympy decides whether two expressions are identical (CAS, not a formal proof)
  numeric   - evaluate both sides at random points; one mismatch refutes
  units     - dimensional analysis over (mass, length, time)
  data      - compare against a simulation of the physical system (independent of the formula)
plus 'code': run the claimed implementation against the formula.
Each claim has known truth, some planted wrong, to see which check catches what.
"""
import math, random
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp

# ---------------------------------------------------------------- dimensions (M, L, T)
DIM = {}
def dims(expr):
    if expr.is_Number or expr in (sp.pi, sp.E):
        return (0, 0, 0)
    if expr.is_Symbol:
        return DIM[expr]
    if expr.is_Add:
        ds = {dims(a) for a in expr.args}
        if len(ds) != 1:
            raise ValueError(f"adds unlike quantities {sorted(ds)}")
        return ds.pop()
    if expr.is_Mul:
        return tuple(sum(c) for c in zip(*(dims(a) for a in expr.args)))
    if expr.is_Pow:
        b, e = expr.args
        if dims(e) != (0, 0, 0) or not e.is_Number:
            raise ValueError("non-numeric exponent")
        return tuple(sp.Rational(x) * e for x in dims(b))
    if isinstance(expr, (sp.sin, sp.cos, sp.exp, sp.log)):
        if dims(expr.args[0]) != (0, 0, 0):
            raise ValueError(f"{expr.func.__name__} of a dimensional quantity")
        return (0, 0, 0)
    if isinstance(expr, sp.Abs):
        return dims(expr.args[0])
    raise ValueError(f"unknown {expr.func}")

def check_units(lhs, rhs):
    try:
        dl, dr = dims(lhs), dims(rhs)
    except ValueError as e:
        return "FAIL", str(e)
    return ("pass", "consistent") if dl == dr else ("FAIL", f"{dl} vs {dr}")

def check_symbolic(lhs, rhs):
    d = sp.simplify(lhs - rhs)
    return ("pass", "identical") if d == 0 else ("FAIL", f"differs by {sp.factor(d)}")

def check_numeric(lhs, rhs, syms, sampler, n=200):
    f = sp.lambdify(syms, lhs - rhs, "math"); r = random.Random(1)
    for _ in range(n):
        pt = sampler(r)
        try:
            v = f(*pt)
        except (ValueError, ZeroDivisionError):
            continue
        scale = 1 + abs(sp.lambdify(syms, lhs, "math")(*pt))
        if abs(v) > 1e-9 * scale:
            return "FAIL", "mismatch at " + ", ".join(f"{s}={x:.3g}" for s, x in zip(syms, pt))
    return "pass", f"{n} random points agree"

# ---------------------------------------------------------------- physical "data": simulations
def sim_pendulum_period(L, g, theta0=0.01):
    rhs = lambda t, y: [y[1], -(g / L) * math.sin(y[0])]
    up = lambda t, y: y[1]; up.direction = 1                     # crossings with angular velocity going + to -
    sol = solve_ivp(rhs, (0, 60), [theta0, 0], events=up, rtol=1e-10, atol=1e-12)
    ts = sol.t_events[0]
    return float(np.mean(np.diff(ts)))

def sim_projectile_range(v, th, g):
    rhs = lambda t, y: [y[2], y[3], 0.0, -g]
    land = lambda t, y: y[1]; land.terminal = True; land.direction = -1
    sol = solve_ivp(rhs, (1e-9, 100), [0, 0, v * math.cos(th), v * math.sin(th)], events=land, rtol=1e-10, atol=1e-12)
    return float(sol.y_events[0][0][0])

def check_data(rhs, syms, sim, sampler, n=6):
    f = sp.lambdify(syms, rhs, "math"); r = random.Random(2)
    for _ in range(n):
        pt = sampler(r); pred, meas = f(*pt), sim(*pt)
        if abs(pred - meas) > 1e-3 * abs(meas):
            return "FAIL", f"predicts {pred:.4g}, simulation gives {meas:.4g}"
    return "pass", f"{n} simulations agree"

def check_code(impl, formula, syms, sampler, n=200):
    f = sp.lambdify(syms, formula, "math"); r = random.Random(3)
    for _ in range(n):
        pt = sampler(r)
        if impl(*pt) != round(f(*pt)) if isinstance(impl(*pt), int) else abs(impl(*pt) - f(*pt)) > 1e-9:
            return "FAIL", f"code {impl(*pt)} vs formula {f(*pt):.6g} at {pt}"
    return "pass", f"{n} inputs agree"

# ---------------------------------------------------------------- the claims
m, v, p, a, b, x, L, g, th, n = sp.symbols("m v p a b x L g theta n", real=True)
M_, L_, T_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
DIM.update({m: M_, v: (0, 1, -1), p: (1, 1, -1), a: L_, b: L_, x: L_, L: L_, g: (0, 1, -2), th: (0, 0, 0), n: (0, 0, 0)})
pos = lambda r, k: [r.uniform(0.1, 10) for _ in range(k)]
anyr = lambda r, k: [r.uniform(-10, 10) for _ in range(k)]

CLAIMS = [
 dict(name="KE from momentum", truth=True, lhs=sp.Rational(1, 2) * m * v**2, rhs=(m * v)**2 / (2 * m),
      syms=(m, v), samp=lambda r: pos(r, 2)),
 dict(name="Square of a difference (sign slip)", truth=False, lhs=(a - b)**2, rhs=a**2 + 2 * a * b + b**2,
      syms=(a, b), samp=lambda r: anyr(r, 2)),
 dict(name="sqrt(x^2) = x (true only for x >= 0)", truth=False, lhs=sp.sqrt(x**2), rhs=x,
      syms=(x,), samp=lambda r: pos(r, 1), note="random tests sample positive x only"),
 dict(name="Pendulum period 2*pi*sqrt(L*g) (dimension error)", truth=False, lhs=None, rhs=2 * sp.pi * sp.sqrt(L * g),
      syms=(L, g), samp=lambda r: [r.uniform(0.5, 3), r.uniform(5, 15)], sim=sim_pendulum_period, expect_dim=T_),
 dict(name="Pendulum period 2*pi*sqrt(L/g)", truth=True, lhs=None, rhs=2 * sp.pi * sp.sqrt(L / g),
      syms=(L, g), samp=lambda r: [r.uniform(0.5, 3), r.uniform(5, 15)], sim=sim_pendulum_period, expect_dim=T_),
 dict(name="Sum 1..n = n(n+1)/2, code off by one", truth=False, lhs=None, rhs=n * (n + 1) / 2,
      syms=(n,), samp=lambda r: [r.randint(1, 500)], code=lambda k: sum(range(k)), code_only=True),
 dict(name="Projectile range v^2*sin(theta)/g (shared misconception)", truth=False, lhs=None,
      rhs=v**2 * sp.sin(th) / g, syms=(v, th, g), samp=lambda r: [r.uniform(5, 30), r.uniform(0.2, 1.3), 9.81],
      code=lambda vv, t, gg: vv * vv * math.sin(t) / gg, sim=sim_projectile_range, expect_dim=L_,
      note="claim, code and its test all come from the same wrong formula"),
]

COLS = ["symbolic", "numeric", "units", "code", "data"]
def run(c):
    out = {}
    if c["lhs"] is not None:
        out["symbolic"] = check_symbolic(c["lhs"], c["rhs"])
        out["numeric"] = check_numeric(c["lhs"], c["rhs"], c["syms"], c["samp"])
        out["units"] = check_units(c["lhs"], c["rhs"])
    elif "expect_dim" in c:                         # a physical formula: its result must have the right dimension
        try:
            d = dims(c["rhs"])
            out["units"] = ("pass", f"dimension {d}") if d == c["expect_dim"] else ("FAIL", f"dimension {d}, expected {c['expect_dim']}")
        except ValueError as e:
            out["units"] = ("FAIL", str(e))
    if "code" in c:
        out["code"] = check_code(c["code"], c["rhs"], c["syms"], c["samp"])
    if "sim" in c:
        out["data"] = check_data(c["rhs"], c["syms"], c["sim"], c["samp"])
    return out

rows = []
for c in CLAIMS:
    res = run(c)
    caught = [k for k, (s, _) in res.items() if s == "FAIL"]
    verdict = "rejected" if caught else "accepted"
    right = (verdict == "accepted") == c["truth"]
    rows.append((c, res, verdict, right))
    print(f"\n{c['name']}   [truth: {'correct' if c['truth'] else 'WRONG'}]  -> {verdict.upper()} {'OK' if right else '<-- ORACLE WRONG'}")
    for k in COLS:
        if k in res:
            print(f"   {k:9s} {res[k][0]:5s} {res[k][1]}")
    if c.get("note"):
        print(f"   note: {c['note']}")

print("\nWhich single check alone would have caught each wrong claim:")
for c, res, verdict, right in rows:
    if not c["truth"]:
        print(f"   {c['name'][:52]:52s} " + "  ".join(f"{k}={'X' if res.get(k, ('-',))[0] == 'FAIL' else ('.' if k in res else '-')}" for k in COLS))
