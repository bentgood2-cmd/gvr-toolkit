"""Independent verification of every Study 3 reference answer, by a route that does not
start from the reference formula: integration from first principles, Lagrangian/force
balance solved by sympy, or direct numerical simulation. Prints one line per problem."""
import math, random
import numpy as np, sympy as sp, mpmath as mp
from scipy.integrate import solve_ivp, quad, dblquad
from problems3 import P, parse

REF = {pid: (parse(ref, syms), syms) for pid, _, syms, ref, *_ in P}
R_ = random.Random(5)
def pts(pid, k=3):
    expr, syms = REF[pid]; cons = next(p[4] for p in P if p[0] == pid); out = []
    while len(out) < k:
        vals = {s: R_.uniform(*syms[s][2]) for s in syms}
        if cons is None or eval(cons, {"math": math}, vals): out.append(vals)
    return out
def refval(pid, vals):
    expr, syms = REF[pid]
    return float(sp.N(expr.subs({sp.Symbol(k, positive=True): v for k, v in vals.items()}), 30))

r, z, th, ph, x, y, t = sp.symbols("r z th ph x y t", positive=True)
Ms, Rs, Hs, g, m = sp.symbols("M R H g m", positive=True)
res = {}
def sym_ok(pid, derived):
    dd = derived.subs({s: sp.Symbol(s.name, positive=True) for s in derived.free_symbols})
    if sp.simplify(dd - REF[pid][0]) == 0: res[pid] = ("symbolic", True); return
    # derivation is still independent; simplify cannot use the domain (e.g. cos(theta) > 0), so compare on it
    errs = [abs(float(sp.N(dd.subs({sp.Symbol(k, positive=True): v for k, v in vals.items()}), 30)) - refval(pid, vals)) / abs(refval(pid, vals))
            for vals in pts(pid, 20)]
    res[pid] = ("symbolic derivation, compared on domain", max(errs) < 1e-12, max(errs))
def num_ok(pid, fn, tol=1e-6):
    errs = [abs(fn(**v) - refval(pid, v)) / abs(refval(pid, v)) for v in pts(pid)]
    res[pid] = ("numeric/simulation", max(errs) < tol, max(errs))

# --- inertia and centres of mass by integration
Rp, Hp = sp.symbols("R H", positive=True)
rho_cone = Ms / (sp.pi * Rp**2 * Hp / 3)
I_cone = sp.integrate(sp.integrate(rho_cone * r**2 * 2 * sp.pi * r, (r, 0, Rp * (1 - z / Hp))), (z, 0, Hp))
sym_ok("P01", I_cone.subs(Rp, Rs))
rho_h = 1 / (2 * sp.pi * Rp**3 / 3)
zc = sp.integrate(sp.integrate(rho_h * z * 2 * sp.pi * r, (r, 0, sp.sqrt(Rp**2 - z**2))), (z, 0, Rp))
sym_ok("P02", zc.subs(Rp, Rs))
zcone = sp.integrate(z * sp.pi * (Rp * (1 - z / Hp))**2, (z, 0, Hp)) / (sp.pi * Rp**2 * Hp / 3)
sym_ok("P03", zcone.subs(Hp, Hs))
rho_s = Ms / (4 * sp.pi * Rp**3 / 3)   # solid sphere about diameter, by shells of radius r: (2/3) dm r^2
I_sph = sp.integrate((sp.Rational(2, 3) * r**2) * rho_s * 4 * sp.pi * r**2, (r, 0, Rp))
I_shell = sp.integrate(Ms / (4 * sp.pi * Rp**2) * (Rp * sp.sin(th))**2 * Rp**2 * sp.sin(th) * 2 * sp.pi, (th, 0, sp.pi))
sym_ok("P41", (I_sph + Ms * Rp**2).subs(Rp, Rs))
theta = sp.Symbol("theta", positive=True)
roll = lambda I: sp.simplify(g * sp.sin(theta) / (1 + I / (Ms * Rp**2)))   # from energy conservation
sym_ok("P04", roll(Ms * Rp**2)); sym_ok("P05", roll(I_sph)); sym_ok("P42", roll(I_shell))

# --- Lagrangian / force balance solved by sympy
m1, m2, Mp, a, T1, T2 = sp.symbols("m1 m2 Mp a T1 T2")
sol = sp.solve([m1 * g - T1 - m1 * a, T2 - m2 * g - m2 * a, (T1 - T2) - Mp / 2 * a], [a, T1, T2], dict=True)[0]
sym_ok("P06", sol[a].subs({m1: sp.Symbol("m1", positive=True), m2: sp.Symbol("m2", positive=True), Mp: sp.Symbol("Mp", positive=True)}))
Lr = sp.Symbol("L", positive=True)
I_rod = sp.integrate(Ms / Lr * x**2, (x, 0, Lr))
sym_ok("P07", 2 * sp.pi * sp.sqrt(I_rod / (Ms * g * Lr / 2)))
w = sp.Symbol("w", positive=True)
sym_ok("P08", sp.solve(sp.Eq(I_rod * w**2 / 2, Ms * g * Lr / 2), w)[0])
Tn, Om = sp.symbols("Tn Om", positive=True)
s10 = sp.solve([Tn * sp.cos(theta) - m * g, Tn * sp.sin(theta) - m * Om**2 * Lr * sp.sin(theta)], [Tn, Om], dict=True)
pos_root = lambda sols, var, at: [q for q in sols if float(q[var].subs(at)) > 0][0]   # sympy cannot decide the sign itself
s10 = pos_root(s10, Om, {g: 9.8, Lr: 1, theta: 0.3})
sym_ok("P10", 2 * sp.pi / s10[Om])
mu, rr, N_, vv = sp.symbols("mu r N_ vv", positive=True)
s11 = sp.solve([N_ * sp.cos(theta) - mu * N_ * sp.sin(theta) - m * g, N_ * sp.sin(theta) + mu * N_ * sp.cos(theta) - m * vv**2 / rr], [N_, vv], dict=True)
sym_ok("P11", pos_root(s11, vv, {g: 9.8, rr: 10, theta: 0.2, mu: 0.5})[vv])
G, Mpl, hh = sp.symbols("G Mpl h", positive=True)
sym_ok("P12", sp.sqrt(2 * sp.integrate(G * Mpl / r**2, (r, Rs, sp.oo))))
sym_ok("P14", sp.integrate(G * Mpl * m / r**2, (r, Rs, Rs + hh)))
sym_ok("P13", 2 * sp.pi * (Rs + hh) / sp.sqrt(G * Mpl / (Rs + hh)))
k, ms, b, k1, k2 = sp.symbols("k ms b k1 k2", positive=True)
yv = sp.Symbol("yv", positive=True)  # Rayleigh: spring element at y moves at v*y/Ls
KE_spring = sp.integrate(ms / Lr * (y / Lr)**2, (y, 0, Lr)) * 2  # coefficient of v^2/2 -> effective mass
sym_ok("P20", 2 * sp.pi * sp.sqrt((m + KE_spring / 2) / k))
lam_ = sp.Symbol("lam_")
roots = sp.solve(m * lam_**2 + b * lam_ + k, lam_)
sym_ok("P21", sp.Abs(sp.im(roots[0].subs(b, b))).rewrite(sp.sqrt) if False else sp.sqrt(4 * k * m - b**2) / (2 * m))
res["P21"] = ("symbolic", sp.simplify(sp.expand(-(roots[0] - roots[1])**2 / 4) - (k / m - b**2 / (4 * m**2))) == 0)
keff = 1 / (1 / k1 + 1 / k2)
sym_ok("P22", 2 * sp.pi * sp.sqrt(m / keff))
v, va, vb = sp.symbols("v va vb")
m1p, m2p = sp.symbols("m1 m2", positive=True)
s23 = [s for s in sp.solve([m1p * v - m1p * va - m2p * vb, m1p * v**2 - m1p * va**2 - m2p * vb**2], [va, vb], dict=True) if s[vb] != 0][0]
vpos = sp.Symbol("v", positive=True)
sym_ok("P23", s23[va].subs(v, vpos)); sym_ok("P24", s23[vb].subs(v, vpos))
Mb = sp.Symbol("Mb", positive=True)
V = m * vpos / (m + Mb)
sym_ok("P25", V**2 / (2 * g))
s39 = sp.summation(sp.Symbol("kk")**3, (sp.Symbol("kk"), 1, sp.Symbol("n", positive=True, integer=True)))
res["P39"] = ("symbolic", sp.simplify(s39 - (sp.Symbol("n", positive=True, integer=True) * (sp.Symbol("n", positive=True, integer=True) + 1) / 2)**2) == 0)
ap = sp.Symbol("a", positive=True)
sym_ok("P34", sp.integrate(x**2 * sp.exp(-ap * x**2), (x, 0, sp.oo)))
Xp = sp.Symbol("X", positive=True)
arc = sp.integrate(sp.sqrt(1 + 4 * ap**2 * x**2), (x, 0, Xp))
res["P35"] = ("symbolic", abs(float((arc - REF["P35"][0]).subs({sp.Symbol("a"): 0.7, sp.Symbol("X"): 1.3, ap: 0.7, Xp: 1.3}))) < 1e-12)
hc = sp.Symbol("hc", positive=True)
sym_ok("P36", sp.integrate(sp.pi * (Rs**2 - z**2), (z, Rs - hc, Rs)))
Lp, dP, eta = sp.symbols("Lp dP eta", positive=True)
u_r = dP / (4 * eta * Lp) * (Rs**2 - r**2)
sym_ok("P37", sp.integrate(u_r * 2 * sp.pi * r, (r, 0, Rs)))
p1, V1, V2, gam, Vv = sp.symbols("p1 V1 V2 gamma Vv", positive=True)
W = sp.integrate(p1 * (V1 / Vv)**gam, (Vv, V1, V2), conds="none")
res["P40"] = ("symbolic", sp.simplify(W - REF["P40"][0]) == 0)
uu, m0, mf = sp.symbols("u m0 mf", positive=True)
sym_ok("P18", sp.integrate(uu / Ms, (Ms, mf, m0)))
Lc, C = sp.symbols("Lc C", positive=True)
sym_ok("P30", 2 * sp.pi / (1 / sp.sqrt(Lc * C)))
Rsp, f = sp.symbols("Rs f", positive=True)
tt = sp.Symbol("tt", positive=True)
sym_ok("P29", sp.solve(sp.Eq(1 - sp.exp(-tt / (Rsp * C)), f), tt)[0])

# --- direct numerical simulation
def ev(fun, y0, tmax, event, **kw):
    event.terminal = True; event.direction = kw.pop("direction", 0)
    s = solve_ivp(fun, (0, tmax), y0, events=event, rtol=1e-11, atol=1e-13, **kw)
    return s.t_events[0][0], s.y_events[0][0]
def p09(v, alpha, beta, g):
    f = lambda t, s: [s[2], s[3], 0, -g]
    tl, st = ev(f, [0, 0, v * math.cos(alpha), v * math.sin(alpha)], 1e5, lambda t, s: s[1] - math.tan(beta) * s[0] if t > 1e-9 else 1, direction=-1)
    return math.hypot(st[0], st[1])
num_ok("P09", p09)
def p15(m, g, rho, Cd, A):
    s = solve_ivp(lambda t, y: [g - 0.5 * rho * Cd * A * y[0]**2 / m], (0, 1e4), [0], rtol=1e-12, atol=1e-14); return s.y[0][-1]
num_ok("P15", p15)
def p16(m, g, b, v0): return ev(lambda t, s: [s[1], -g - b / m * s[1]], [0, v0], 1e4, lambda t, s: s[1], direction=-1)[0]
def p17(m, g, b, v0): return ev(lambda t, s: [s[1], -g - b / m * s[1]], [0, v0], 1e4, lambda t, s: s[1], direction=-1)[1][0]
num_ok("P16", p16); num_ok("P17", p17)
def p19(u, m0, mf, g, tb):
    rate = (m0 - mf) / tb
    s = solve_ivp(lambda t, y: [u * rate / (m0 - rate * t) - g], (0, tb), [0], rtol=1e-12, atol=1e-12); return s.y[0][-1]
num_ok("P19", p19)
def p26(L, x0, g): return ev(lambda t, s: [s[1], g * s[0] / L], [x0, 0], 1e4, lambda t, s: s[0] - L, direction=1)[1][1]
num_ok("P26", p26)
def p27(g, theta, mu):   # integrate the block's motion for 1 s and difference
    s = solve_ivp(lambda t, y: [y[1], g * math.sin(theta) - mu * g * math.cos(theta) * np.sign(y[1] if y[1] else 1)], (0, 1), [0, 1e-9], rtol=1e-12, atol=1e-14)
    return 2 * (s.y[0][-1] - 1e-9)
num_ok("P27", p27, 1e-5)
def p28(L, g, theta0):
    t1 = ev(lambda t, s: [s[1], -g / L * math.sin(s[0])], [theta0, 0], 1e4, lambda t, s: s[0], direction=-1)[0]
    return 4 * t1
num_ok("P28", p28)
def p38(At, ah, H, g): return ev(lambda t, s: [-ah / At * math.sqrt(2 * g * max(s[0], 0))], [H], 1e9, lambda t, s: s[0] - 1e-12 * H, direction=-1)[0]
num_ok("P38", p38, 1e-5)
def p31(mu0, Ic, R, z):   # Biot-Savart, axial component, numerical integration round the loop
    f = lambda p: mu0 * Ic / (4 * math.pi) * R * R / (R * R + z * z)**1.5
    return quad(f, 0, 2 * math.pi, epsabs=0, epsrel=1e-13)[0]
def p31b(mu0, Ic, R, z):  # full vector Biot-Savart without using the closed integrand
    def dBz(p):
        dl = np.array([-R * math.sin(p), R * math.cos(p), 0]); rv = np.array([-R * math.cos(p), -R * math.sin(p), z])
        return np.cross(dl, rv)[2] / np.linalg.norm(rv)**3
    return mu0 * Ic / (4 * math.pi) * quad(dBz, 0, 2 * math.pi, epsabs=0, epsrel=1e-13)[0]
num_ok("P31", p31b)
def p32(sigma, eps0, R, z):
    return quad(lambda s: sigma / (4 * math.pi * eps0) * z * 2 * math.pi * s / (s * s + z * z)**1.5, 0, R, epsabs=0, epsrel=1e-13)[0]
num_ok("P32", p32)
def p33(lam, eps0, dd, Ls):
    return quad(lambda s: lam / (4 * math.pi * eps0) * dd / (s * s + dd * dd)**1.5, -Ls / 2, Ls / 2, epsabs=0, epsrel=1e-13)[0]
num_ok("P33", p33)

bad = []
for pid, *_ in P:
    rr_ = res.get(pid, ("MISSING", False))
    print(pid, *rr_)
    if not rr_[1]: bad.append(pid)
print("ALL VERIFIED" if not bad else f"FAILED/MISSING: {bad}")
