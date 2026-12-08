"""Study 6 reference check, independent of the parts algebra in problems6.py:
1. each body's mass distribution is built from its geometry alone (rods as fine 1-D point sets, plates and
   disks as 2-D grids with holes removed by an indicator), normalised to the stated mass, and integrated
   numerically for the moment of inertia about the pivot and the centre of mass;
2. the period is measured by simulating the physical pendulum at small amplitude, and the maximum angular
   speed by simulating release with the centre of mass level with the pivot.
Each reference must agree to 1e-3 relative (grid discretisation) at three random parameter sets."""
import math, random
import numpy as np
from scipy.integrate import solve_ivp
import mpmath as mp
from problems6 import P6, parse

G = 9.81
def rod(Mass, x0, y0, x1, y1, n=200001):
    t = (np.arange(n) + 0.5) / n
    return np.c_[x0 + (x1 - x0) * t, y0 + (y1 - y0) * t], np.full(n, Mass / n)
def plate(Mass, inside, box, n=3000):
    (xa, xb), (ya, yb) = box
    xs = xa + (np.arange(n) + 0.5) * (xb - xa) / n; ys = ya + (np.arange(n) + 0.5) * (yb - ya) / n
    X, Y = np.meshgrid(xs, ys); keep = inside(X, Y)
    pts = np.c_[X[keep], Y[keep]]
    return pts, np.full(len(pts), Mass / len(pts))
def point(Mass, x, y): return np.array([[x, y]]), np.array([Mass])

def geometry(name, v):
    """Mass points of the body, pivot at the origin; built from the description, not from part formulas."""
    if name == "rod_bead": parts = [rod(v["M"], 0, 0, v["L"], 0), point(v["m"], v["a"], 0)]
    elif name == "rod_offpivot_mass": parts = [rod(v["M"], -v["p"], 0, v["L"] - v["p"], 0), point(v["m"], v["L"] - v["p"], 0)]
    elif name in ("rod_disk_bob", "rod_ring_bob"):
        L, R = v["L"], v["R"]
        if name == "rod_disk_bob":
            bob = plate(v["Md"], lambda X, Y: (X - L)**2 + Y**2 <= R**2, ((L - R, L + R), (-R, R)))
        else:
            th = (np.arange(400000) + 0.5) / 400000 * 2 * math.pi
            bob = (np.c_[L + R * np.cos(th), R * np.sin(th)], np.full(len(th), v["Mr"] / len(th)))
        parts = [rod(v["M"], 0, 0, L, 0), bob]
    elif name == "rod_free_disk":   # a disk on a frictionless axle, starting without spin, never spins: it moves as a point mass
        parts = [rod(v["M"], 0, 0, v["L"], 0), point(v["Md"], v["L"], 0)]
    elif name in ("holed_disk_centre", "holed_disk_rim"):
        R, r, d_ = v["R"], v["r"], v["dd"]; cx = 0.0 if name == "holed_disk_centre" else R
        inside = lambda X, Y: ((X - cx)**2 + Y**2 <= R**2) & ((X - cx - d_)**2 + Y**2 > r**2)
        parts = [plate(v["M"], inside, ((cx - R, cx + R), (-R, R)), n=4000)]
    elif name == "L_shape": parts = [rod(v["M1"], 0, 0, v["L1"], 0), rod(v["M2"], v["L1"], 0, v["L1"], v["L2"])]
    elif name == "T_shape": parts = [rod(v["M1"], 0, 0, v["L1"], 0), rod(v["M2"], v["L1"], -v["L2"] / 2, v["L1"], v["L2"] / 2)]
    elif name == "plate_corner_mass":
        s = v["s"]; parts = [plate(v["M"], lambda X, Y: np.ones_like(X, bool), ((0, s), (0, s))), point(v["m"], s, s)]
    elif name == "half_disk_mass":
        R = v["R"]; parts = [plate(v["M"], lambda X, Y: (X >= 0) & (X**2 + Y**2 <= R**2), ((0, R), (-R, R))), point(v["m"], R, 0)]
    elif name == "annulus_rim":
        R, r = v["R"], v["r"]; parts = [plate(v["M"], lambda X, Y: ((X - R)**2 + Y**2 <= R**2) & ((X - R)**2 + Y**2 >= r**2), ((0, 2 * R), (-R, R)), n=4000)]
    pts = np.vstack([q[0] for q in parts]); w = np.concatenate([q[1] for q in parts])
    return pts, w

def numeric(name, v, kind):
    pts, w = geometry(name, v); Mt = w.sum()
    I = float((w * (pts**2).sum(1)).sum()); cm = (w[:, None] * pts).sum(0) / Mt; h = float(np.hypot(*cm))
    if kind == "I": return I
    rhs = lambda t, y: [y[1], -Mt * G * h * math.sin(y[0]) / I]
    if kind == "T":   # quarter period from small amplitude to the bottom, times four
        ev = lambda t, y: y[0]; ev.terminal = True; ev.direction = -1
        s = solve_ivp(rhs, (0, 1e4), [1e-5, 0], events=ev, rtol=1e-11, atol=1e-16); return 4 * s.t_events[0][0]
    ev = lambda t, y: y[0]; ev.terminal = True; ev.direction = -1
    s = solve_ivp(rhs, (0, 1e4), [math.pi / 2, 0], events=ev, rtol=1e-11, atol=1e-13); return abs(s.y_events[0][0][1])

R_ = random.Random(66); bad = []
for pid, text, syms, ref, cons, lims, name, kind in P6:
    expr = parse(ref, syms); worst = 0
    for _ in range(3):
        while True:
            v = {k: R_.uniform(*syms[k][2]) for k in syms}
            v["g"] = G if "g" in syms else None
            if cons is None or eval(cons, {"math": math}, v): break
        vals = {k: x for k, x in v.items() if k in syms}
        if "g" in syms: vals["g"] = G
        exact = float(mp.mpf(str(expr.subs({__import__("sympy").Symbol(k, positive=True): x for k, x in vals.items()}).evalf(30))))
        num = numeric(name, vals, kind)
        worst = max(worst, abs(num / exact - 1))
    ok = worst < 1e-3
    print(f"{pid} {name:18s} {kind}  worst {worst:.1e}  {'ok' if ok else 'MISMATCH'}")
    if not ok: bad.append(pid)
print("ALL VERIFIED" if not bad else f"MISMATCH: {bad}")
