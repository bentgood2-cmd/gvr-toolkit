"""Fused-oracle mutation study (see PREDICTIONS.md, written before this ran).
Every single-edit mutant of 20 correct mechanics formulas is judged by check families
that draw their truth from different sources; we measure each alone, fused, and how
their misses overlap."""
import json, math, random, itertools
from collections import defaultdict
import sympy as sp
from scipy.integrate import solve_ivp

m, v, h, g, L, k, x, r, mu, F, t, th, d = sp.symbols("m v h g L k x r mu F t theta d", positive=True)
M_, L_, T_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def comb(*ds): return tuple(sum(c) for c in zip(*ds))
def sc(dm, s): return tuple(sp.Rational(c) * s for c in dm)
DIM = {m: M_, v: (0, 1, -1), h: L_, g: (0, 1, -2), L: L_, k: (1, 0, -2), x: L_, r: L_, mu: (0, 3, -2),
       F: (1, 1, -2), t: T_, th: (0, 0, 0), d: L_}

def dims(e):
    if e.is_Number or e in (sp.pi, sp.E): return (0, 0, 0)
    if e.is_Symbol: return DIM[e]
    if e.is_Add:
        ds = {dims(a) for a in e.args}
        if len(ds) != 1: raise ValueError("unlike terms")
        return ds.pop()
    if e.is_Mul: return comb(*(dims(a) for a in e.args))
    if e.is_Pow:
        b, ex = e.args
        if not ex.is_Number: raise ValueError("symbolic exponent")
        return sc(dims(b), ex)
    if isinstance(e, (sp.sin, sp.cos)):
        if dims(e.args[0]) != (0, 0, 0): raise ValueError("trig of dimensional")
        return (0, 0, 0)
    raise ValueError(str(e.func))

# ------------------------------------------------------------------ simulations (equations of motion, not formulas)
OPT = dict(rtol=1e-10, atol=1e-12)
def _period(rhs, y0, tmax):
    ev = lambda tt, y: y[1]; ev.direction = -1
    s = solve_ivp(rhs, (0, tmax), y0, events=ev, **OPT); te = s.t_events[0]
    return float(sum(b - a for a, b in zip(te, te[1:])) / (len(te) - 1))
def sim_pendulum(L_, g_):   return _period(lambda tt, y: [y[1], -(g_ / L_) * math.sin(y[0])], [1e-4, 0], 40 * math.sqrt(L_ / g_) + 1)
def sim_spring(m_, k_):     return _period(lambda tt, y: [y[1], -(k_ / m_) * y[0]], [0.01, 0], 40 * math.sqrt(m_ / k_) + 1)
def _fall(h_, g_):
    ev = lambda tt, y: y[0]; ev.terminal = True; ev.direction = -1
    s = solve_ivp(lambda tt, y: [y[1], -g_], (0, 1e4), [h_, 0], events=ev, **OPT)
    return s.t_events[0][0], abs(s.y_events[0][0][1])
def sim_fall_speed(g_, h_): return _fall(h_, g_)[1]
def sim_fall_time(g_, h_):  return _fall(h_, g_)[0]
def _proj(v_, th_, g_):
    up = lambda tt, y: y[3]; up.direction = -1
    land = lambda tt, y: y[1]; land.terminal = True; land.direction = -1
    s = solve_ivp(lambda tt, y: [y[2], y[3], 0, -g_], (1e-12, 1e4), [0, 0, v_ * math.cos(th_), v_ * math.sin(th_)], events=[up, land], **OPT)
    return s.y_events[1][0][0], s.y_events[0][0][1], s.t_events[1][0]
def sim_range(v_, th_, g_):  return _proj(v_, th_, g_)[0]
def sim_height(v_, th_, g_): return _proj(v_, th_, g_)[1]
def sim_flight(v_, th_, g_): return _proj(v_, th_, g_)[2]
def sim_orbit_period(r_, mu_):
    vc = math.sqrt(mu_ / r_)
    def rhs(tt, y):
        rr = math.hypot(y[0], y[1]); return [y[2], y[3], -mu_ * y[0] / rr**3, -mu_ * y[1] / rr**3]
    ev = lambda tt, y: y[1]; ev.direction = 1
    s = solve_ivp(rhs, (1e-9, 4 * 2 * math.pi * r_ / vc), [r_, 0, 0, vc], events=ev, **OPT)
    te = s.t_events[0]; return float(te[1] - te[0])
def sim_impulse(F_, t_, m_): return float(solve_ivp(lambda tt, y: [F_ / m_], (0, t_), [0], **OPT).y[0][-1])
def sim_distance(g_, t_):    return float(solve_ivp(lambda tt, y: [y[1], g_], (0, t_), [0, 0], **OPT).y[0][-1])

# ------------------------------------------------------------------ corpus
# name, formula, variables (order), domain per variable, worked examples, simulation
EX1 = {m: 2, v: 3, h: 10, g: 9.81, L: 1, k: 50, x: 0.1, r: 7e6, mu: 3.986e14, F: 10, t: 2, th: math.pi / 4, d: 5}
EX2 = {m: 1, v: 10, h: 5, g: 9.8, L: 2, k: 200, x: 0.05, r: 4.2e7, mu: 3.986e14, F: 4, t: 3, th: math.pi / 6, d: 2}
DOM = {m: (0.1, 10), v: (1, 30), h: (0.5, 50), g: (1, 25), L: (0.2, 5), k: (1, 500), x: (0.01, 1), r: (7e6, 5e7),
       mu: (1e14, 5e14), F: (0.5, 50), t: (0.1, 10), th: (0.05, 1.5), d: (0.1, 20)}
CORPUS = [
 ("kinetic energy",         m * v**2 / 2,                       (m, v), None),
 ("gravitational PE",       m * g * h,                          (m, g, h), None),
 ("spring PE",              k * x**2 / 2,                       (k, x), None),
 ("momentum",               m * v,                              (m, v), None),
 ("pendulum period",        2 * sp.pi * sp.sqrt(L / g),         (L, g), sim_pendulum),
 ("spring period",          2 * sp.pi * sp.sqrt(m / k),         (m, k), sim_spring),
 ("free-fall speed",        sp.sqrt(2 * g * h),                 (g, h), sim_fall_speed),
 ("free-fall time",         sp.sqrt(2 * h / g),                 (g, h), sim_fall_time),
 ("projectile range",       v**2 * sp.sin(2 * th) / g,          (v, th, g), sim_range),
 ("projectile max height",  v**2 * sp.sin(th)**2 / (2 * g),     (v, th, g), sim_height),
 ("projectile flight time", 2 * v * sp.sin(th) / g,             (v, th, g), sim_flight),
 ("centripetal accel",      v**2 / r,                           (v, r), None),
 ("circular orbit speed",   sp.sqrt(mu / r),                    (mu, r), None),
 ("orbital period",         2 * sp.pi * sp.sqrt(r**3 / mu),     (r, mu), sim_orbit_period),
 ("escape speed",           sp.sqrt(2 * mu / r),                (mu, r), None),
 ("work",                   F * d,                              (F, d), None),
 ("power",                  F * v,                              (F, v), None),
 ("impulse speed change",   F * t / m,                          (F, t, m), sim_impulse),
 ("distance from rest",     g * t**2 / 2,                       (g, t), sim_distance),
 ("horizontal velocity",    v * sp.cos(th),                     (v, th), None),
]

# ------------------------------------------------------------------ single-edit mutants
def mutants(e):
    out = []
    if e.is_Number:
        alts = {e * 2: "const x2", e / 2: "const /2", -e: "sign flip"}
        if e == 2: alts[sp.Integer(1)] = "const 2->1"
        out += [(a, lab) for a, lab in alts.items()]
    if e.is_Pow:
        b, ex = e.args
        out += [(b ** (-ex), "exponent inverted"), (b, "exponent dropped"), (b ** (ex * 2), "exponent doubled"),
                (b ** (ex / 2), "exponent halved")]
    if isinstance(e, sp.sin): out.append((sp.cos(e.args[0]), "sin<->cos"))
    if isinstance(e, sp.cos): out.append((sp.sin(e.args[0]), "sin<->cos"))
    if e.is_Mul:
        for i, a in enumerate(e.args):
            rest = [b for j, b in enumerate(e.args) if j != i]
            out.append((sp.Mul(*rest), "factor dropped"))
            out.append((sp.Mul(*rest) / a, "factor moved num<->den"))
    for i, a in enumerate(e.args):
        for ma, lab in mutants(a):
            args = list(e.args); args[i] = ma
            out.append((e.func(*args), lab))
    return out

def safe(f, pt):
    try:
        val = f(*pt)
        return val if isinstance(val, (int, float)) and math.isfinite(val) else None
    except (ValueError, ZeroDivisionError, OverflowError, TypeError):
        return None

def close(a, b, tol=1e-6):
    # purely relative (v1 used tol*max(1,|b|), an ABSOLUTE tolerance for values below 1:
    # centripetal accelerations of ~1e-6 then passed almost anything)
    return a is not None and b is not None and abs(a - b) <= tol * max(abs(b), 1e-300)

rows = []
for name, truth, syms, sim in CORPUS:
    ft = sp.lambdify(syms, truth, "math")
    seen = set()
    for mut, op in mutants(truth):
        if mut.has(sp.zoo, sp.nan) or sp.simplify(mut - truth) == 0:
            continue
        key = sp.srepr(sp.simplify(mut))
        if key in seen:
            continue
        seen.add(key)
        fm = sp.lambdify(syms, mut, "math")
        # units
        try: units_ok = dims(mut) == dims(truth)
        except ValueError: units_ok = False
        # worked examples (two textbook points)
        ex_ok = all(close(safe(fm, [E[s] for s in syms]), ft(*[E[s] for s in syms])) for E in (EX1, EX2))
        # H6 sensitivity (study 2 pre-registration): one example only, and 3-significant-figure tolerance
        ex1_ok = close(safe(fm, [EX1[s] for s in syms]), ft(*[EX1[s] for s in syms]))
        ex_sf_ok = all(close(safe(fm, [E[s] for s in syms]), ft(*[E[s] for s in syms]), 5e-3) for E in (EX1, EX2))
        ex1_sf_ok = close(safe(fm, [EX1[s] for s in syms]), ft(*[EX1[s] for s in syms]), 5e-3)
        # reference: 200 random points vs an independent implementation of the truth
        R = random.Random(hash(name) & 0xffff)
        pts = [[R.uniform(*DOM[s]) for s in syms] for _ in range(200)]
        ref_ok = all(close(safe(fm, p), ft(*p)) for p in pts)
        # data: simulation of the equations of motion at 3 random points
        data_ok = None
        if sim is not None:
            R2 = random.Random(7)
            dp = [[R2.uniform(*DOM[s]) for s in syms] for _ in range(3)]
            data_ok = all(close(safe(fm, p), sim(*p), 1e-3) for p in dp)
        rows.append(dict(formula=name, mutant=str(mut), op=op, has_sim=sim is not None,
                         units=units_ok, examples=ex_ok, reference=ref_ok, data=data_ok, self=True,
                         ex1=ex1_ok, ex_sf=ex_sf_ok, ex1_sf=ex1_sf_ok))

# sanity: no false alarms on the correct formulas
false_alarms = []
for name, truth, syms, sim in CORPUS:
    ft = sp.lambdify(syms, truth, "math")
    if dims(truth) is None: false_alarms.append((name, "units"))
    if sim is not None:
        R2 = random.Random(7)
        for p in [[R2.uniform(*DOM[s]) for s in syms] for _ in range(3)]:
            if not close(ft(*p), sim(*p), 1e-3): false_alarms.append((name, "data", p))

def rate(rs, key):           # fraction CAUGHT (check failed)
    rs = [q for q in rs if q[key] is not None]
    return sum(not q[key] for q in rs) / len(rs), len(rs)

N = len(rows); sims = [q for q in rows if q["has_sim"]]
res = {"n_mutants": N, "n_formulas": len(CORPUS), "n_with_sim": len(sims), "false_alarms": false_alarms}
res["caught_all"] = {k: rate(rows, k) for k in ("units", "examples", "reference", "self")}
res["H6_sensitivity"] = {k: rate(rows, k) for k in ("examples", "ex1", "ex_sf", "ex1_sf")}
res["H6_ex1_missed"] = [(q["formula"], q["mutant"], q["op"]) for q in rows if q["ex1"]]
res["H6_ex1_sf_missed"] = [(q["formula"], q["mutant"], q["op"]) for q in rows if q["ex1_sf"]]
res["caught_sim_subset"] = {k: rate(sims, k) for k in ("units", "examples", "data", "reference")}
fused = lambda q, ks: any(q[k] is False for k in ks)
res["fused"] = {
 "units+examples (all)": sum(fused(q, ["units", "examples"]) for q in rows) / N,
 "units+examples+data (sim subset)": sum(fused(q, ["units", "examples", "data"]) for q in sims) / len(sims),
 "units+data (sim subset)": sum(fused(q, ["units", "data"]) for q in sims) / len(sims),
}
# independence: observed joint miss vs product of single miss rates
def indep(rs, a, b):
    ma = sum(bool(q[a]) for q in rs) / len(rs); mb = sum(bool(q[b]) for q in rs) / len(rs)
    joint = sum(bool(q[a]) and bool(q[b]) for q in rs) / len(rs)
    return {"miss_a": ma, "miss_b": mb, "product": ma * mb, "joint": joint, "ratio": joint / (ma * mb) if ma * mb else None}
res["independence"] = {"units~examples (all)": indep(rows, "units", "examples"),
                       "units~data (sim)": indep(sims, "units", "data"),
                       "examples~data (sim)": indep(sims, "examples", "data")}
by_op = defaultdict(lambda: defaultdict(int))
for q in rows:
    b = by_op[q["op"]]; b["n"] += 1
    for kk in ("units", "examples", "reference"): b[kk] += not q[kk]
    b["fused_ue"] += fused(q, ["units", "examples"])
res["by_operator"] = {op: dict(v_) for op, v_ in sorted(by_op.items())}
res["escaped_units_and_examples"] = [(q["formula"], q["mutant"], q["op"], q["data"]) for q in rows
                                     if q["units"] and q["examples"]]
res["escaped_units"] = sum(q["units"] for q in rows)

print(json.dumps({k: v_ for k, v_ in res.items() if k not in ("escaped_units_and_examples", "by_operator")}, indent=1, default=str))
print("\nby operator (caught counts):")
for op, b in res["by_operator"].items():
    print(f"  {op:24s} n={b['n']:3d} units={b['units']:3d} examples={b['examples']:3d} fused={b['fused_ue']:3d} reference={b['reference']:3d}")
print("\nescaped units AND examples:")
for e in res["escaped_units_and_examples"]:
    print("  ", e)
json.dump(res, open("/home/claude/oracle_spike/study_results.json", "w"), indent=1, default=str)
json.dump(rows, open("/home/claude/oracle_spike/study_rows.json", "w"), indent=1)
