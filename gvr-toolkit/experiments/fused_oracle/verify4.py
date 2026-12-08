"""Independent verification of every Study 4 reference: first-principles integration, force/energy
equations solved by sympy, or numerical simulation. No derivation starts from the reference formula."""
import math, random
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad, dblquad
from problems4 import P, parse

REF = {pid: (parse(ref, syms), syms) for pid, _, syms, ref, *_ in P}
CONS = {p[0]: p[4] for p in P}
R_ = random.Random(9)
POS = lambda name: sp.Symbol(name, positive=True)
def pts(pid, k=3):
    syms = REF[pid][1]; out = []
    while len(out) < k:
        v = {s: R_.uniform(*syms[s][2]) for s in syms}
        if CONS[pid] is None or eval(CONS[pid], {"math": math}, v): out.append(v)
    return out
def refval(pid, v): return float(sp.N(REF[pid][0].subs({POS(k): x for k, x in v.items()}), 30))
res = {}
def sym_ok(pid, derived, k=20):
    dd = derived.subs({s: POS(s.name) for s in derived.free_symbols})
    if sp.simplify(dd - REF[pid][0]) == 0: res[pid] = ("symbolic", True); return
    errs = [abs(float(sp.N(dd.subs({POS(a): b for a, b in v.items()}), 30)) / refval(pid, v) - 1) for v in pts(pid, k)]
    res[pid] = ("derivation, compared on domain", max(errs) < 1e-10, max(errs))
def num_ok(pid, fn, tol=1e-6, k=3):
    errs = [abs(fn(**v) / refval(pid, v) - 1) for v in pts(pid, k)]
    res[pid] = ("numeric/simulation", max(errs) < tol, max(errs))
def pick(sols, var, at): return [q for q in sols if float(q[var].subs(at)) > 0][0]

x, y, z, r, t, th, ph = sp.symbols("x y z r t th ph", real=True)
M, Lr, R, H, g, a, b, m = [POS(s) for s in ["M", "L", "R", "H", "g", "a", "b", "m"]]
theta, mu = POS("theta"), POS("mu")
# Q01 rod pivoted off centre: I by integration, small-oscillation period
dp = POS("dp")
I1 = sp.integrate(M / Lr * (x - dp)**2, (x, -Lr / 2, Lr / 2))
sym_ok("Q01", 2 * sp.pi * sp.sqrt(I1 / (M * g * dp)))
# Q02 yo-yo: translation + rotation with rolling constraint on the axle
Ro, ra, A_, Tn = POS("Ro"), POS("ra"), sp.Symbol("A_"), sp.Symbol("Tn")
s2 = sp.solve([M * g - Tn - M * A_, Tn * ra - (M * Ro**2 / 2) * A_ / ra], [A_, Tn], dict=True)[0]
sym_ok("Q02", s2[A_])
# Q03/Q04 incline Atwood with disk pulley
m1, m2, Mp = POS("m1"), POS("m2"), POS("Mp"); T1, T2 = sp.symbols("T1 T2")
s3 = sp.solve([m2 * g - T2 - m2 * A_, T1 - m1 * g * sp.sin(theta) - m1 * A_, (T2 - T1) - Mp / 2 * A_], [A_, T1, T2], dict=True)[0]
sym_ok("Q03", s3[A_])
s4 = sp.solve([m2 * g - T2 - m2 * A_, T1 - m1 * g * sp.sin(theta) - mu * m1 * g * sp.cos(theta) - m1 * A_, (T2 - T1) - Mp / 2 * A_], [A_, T1, T2], dict=True)[0]
sym_ok("Q04", s4[A_])
# Q05 ball rolling in bowl: Lagrangian, small oscillations (omega_ball = (Rb-rb) phidot / rb)
rb, Rb = POS("rb"), POS("Rb")
KEc = sp.Rational(1, 2) * M * (Rb - rb)**2 + sp.Rational(1, 2) * (sp.Rational(2, 5) * M * rb**2) * ((Rb - rb) / rb)**2   # coefficient of phidot^2
PEk = sp.diff(-M * g * (Rb - rb) * sp.cos(ph), ph, 2).subs(ph, 0)
sym_ok("Q05", 2 * sp.pi * sp.sqrt(2 * KEc / PEk))
# Q06 ladder: simulate with both contacts, stop when the wall's normal force reaches zero
def q06(L, y0):
    gg = 9.81; Ic = L**2 / 12          # per unit mass; angle phi from the floor
    def rhs(t, s): phi, w = s; return [w, -(gg * L / 2 * math.cos(phi)) / (Ic + L**2 / 4)]
    def wall(t, s):                    # horizontal acceleration of the centre = wall normal force / m
        phi, w = s; al = rhs(t, s)[1]
        return -(L / 2) * (-math.sin(phi) * al - math.cos(phi) * w**2) * -1
    def nwall(t, s):
        phi, w = s; al = rhs(t, s)[1]; return (L / 2) * (math.sin(phi) * al + math.cos(phi) * w**2) * -1
    nwall.terminal = True; nwall.direction = -1
    s = solve_ivp(rhs, (0, 100), [math.asin(y0 / L), 0], events=nwall, rtol=1e-12, atol=1e-14)
    return L * math.sin(s.y_events[0][0][0])
num_ok("Q06", q06)
# Q07 bead on rotating hoop: stationary point of the effective potential
w = POS("w")
U = -g * R * sp.cos(th) - sp.Rational(1, 2) * w**2 * R**2 * sp.sin(th)**2
sol7 = [s for s in sp.solve(sp.diff(U, th), th) if s.has(w)]
num_ok("Q07", lambda R, w, g: min(float(sp.N(s.subs({POS("R"): R, POS("w"): w, POS("g"): g}))) for s in sol7 if float(sp.N(s.subs({POS("R"): R, POS("w"): w, POS("g"): g}))) > 0))
# Q08 disk pivoted on rim; Q09 square plate pivoted at corner (I by area integrals)
Idisk = sp.integrate(sp.integrate(M / (sp.pi * R**2) * ((r * sp.cos(th) - R)**2 + (r * sp.sin(th))**2) * r, (r, 0, R)), (th, 0, 2 * sp.pi))
sym_ok("Q08", 2 * sp.pi * sp.sqrt(Idisk / (M * g * R)))
Isq = sp.integrate(sp.integrate(M / a**2 * (x**2 + y**2), (x, 0, a)), (y, 0, a))
sym_ok("Q09", 2 * sp.pi * sp.sqrt(Isq / (M * g * a / sp.sqrt(2))))
# Q10 cylinder about a central diameter (x-axis): volume integral of y^2 + z^2, axis along z
Lc = POS("Lc")
I10 = sp.integrate(sp.integrate(sp.integrate(M / (sp.pi * R**2 * Lc) * ((r * sp.sin(th))**2 + z**2) * r, (r, 0, R)), (th, 0, 2 * sp.pi)), (z, -Lc / 2, Lc / 2))
sym_ok("Q10", I10)
# Q11 plate about its diagonal: squared distance to the line through (0,0) and (a,b)
I11 = sp.integrate(sp.integrate(M / (a * b) * (b * x - a * y)**2 / (a**2 + b**2), (x, 0, a)), (y, 0, b))
sym_ok("Q11", I11)
# Q12 cone, apex at origin, axis along z; axis of rotation = x through apex: y^2 + z^2
I12 = sp.integrate(sp.integrate(sp.integrate(M / (sp.pi * R**2 * H / 3) * ((r * sp.sin(th))**2 + z**2) * r, (r, 0, R * z / H)), (th, 0, 2 * sp.pi)), (z, 0, H))
sym_ok("Q12", I12)
# Q13 hemispherical shell centre of mass; Q14 frustum
zc13 = sp.integrate(R * sp.cos(th) * 2 * sp.pi * R**2 * sp.sin(th), (th, 0, sp.pi / 2)) / (2 * sp.pi * R**2)
sym_ok("Q13", zc13)
ra_, rt = POS("ra"), POS("rt")
rad = ra_ + (rt - ra_) * z / H
sym_ok("Q14", sp.integrate(z * sp.pi * rad**2, (z, 0, H)) / sp.integrate(sp.pi * rad**2, (z, 0, H)))
# Q15 horizontal throw down a slope: simulate until it meets the slope
def q15(v, beta, g):
    ev = lambda t, s: s[1] + math.tan(beta) * s[0] if t > 1e-9 else 1   # above the slope until it lands
    ev.terminal = True; ev.direction = -1
    s = solve_ivp(lambda t, s: [s[2], s[3], 0, -g], (0, 1e5), [0, 0, v, 0], events=ev, rtol=1e-12, atol=1e-14)
    p = s.y_events[0][0]; return math.hypot(p[0], p[1])
num_ok("Q15", q15)
# Q16 banked curve, friction up the slope at minimum speed
N_, vv, rr = sp.symbols("N_ vv"), sp.Symbol("vv"), POS("r")
N_ = sp.Symbol("N_")
s16 = sp.solve([N_ * sp.cos(theta) + mu * N_ * sp.sin(theta) - m * g, N_ * sp.sin(theta) - mu * N_ * sp.cos(theta) - m * vv**2 / rr], [N_, vv], dict=True)
sym_ok("Q16", pick(s16, vv, {g: 9.8, rr: 10, theta: 0.8, mu: 0.3})[vv])
# Q17/Q18 wedge: Lagrangian in X (wedge) and s (block along face)
Mw = POS("Mw"); Xdd, sdd = sp.symbols("Xdd sdd")
# block position: (X + s cos, -s sin); equations from d/dt dL/dqdot = dL/dq
eqX = (Mw + m) * Xdd + m * sp.cos(theta) * sdd
eqs = m * sdd + m * sp.cos(theta) * Xdd - m * g * sp.sin(theta)
s17 = sp.solve([eqX, eqs], [Xdd, sdd], dict=True)[0]
sym_ok("Q17", -s17[Xdd]); sym_ok("Q18", s17[sdd])
# Q19-Q22 quadratic drag: simulate
def q19(m, g, kq, f):
    vt = math.sqrt(m * g / kq); ev = lambda t, s: s[0] - f * vt; ev.terminal = True
    return solve_ivp(lambda t, s: [g - kq / m * s[0]**2], (0, 1e6), [0], events=ev, rtol=1e-12, atol=1e-14).t_events[0][0]
def up(m, g, kq, v0):
    ev = lambda t, s: s[1]; ev.terminal = True; ev.direction = -1
    s = solve_ivp(lambda t, s: [s[1], -g - kq / m * s[1] * abs(s[1])], (0, 1e6), [0, v0], events=ev, rtol=1e-12, atol=1e-14)
    return s.t_events[0][0], s.y_events[0][0][0]
def q22(m, g, kq, vs):
    ev = lambda t, s: s[1] - vs; ev.terminal = True
    s = solve_ivp(lambda t, s: [s[1], g - kq / m * s[1]**2], (0, 1e6), [0, 0], events=ev, rtol=1e-12, atol=1e-14)
    return s.y_events[0][0][0]
num_ok("Q19", q19); num_ok("Q20", lambda **k: up(**k)[1]); num_ok("Q21", lambda **k: up(**k)[0]); num_ok("Q22", q22)
def q23(u, m0, mf, g, tb):
    rate = (m0 - mf) / tb
    s = solve_ivp(lambda t, s: [s[1], u * rate / (m0 - rate * t) - g], (0, tb), [0, 0], rtol=1e-12, atol=1e-12)
    return s.y[0][-1]
num_ok("Q23", q23, 1e-6)
# Q24/Q25 energy balance, positive root
X_, k_, ds, Lb = sp.Symbol("X_"), POS("k"), POS("ds"), POS("Lb")
s24 = sp.solve(sp.Rational(1, 2) * k_ * X_**2 - m * g * sp.sin(theta) * (ds + X_), X_)
sym_ok("Q24", max(s24, key=lambda e: float(e.subs({k_: 100, m: 1, g: 9.8, theta: 0.5, ds: 1}))))
s25 = sp.solve(sp.Rational(1, 2) * k_ * X_**2 - m * g * (Lb + X_), X_)
sym_ok("Q25", max(s25, key=lambda e: float(e.subs({k_: 100, m: 1, g: 9.8, Lb: 1}))))
# Q26 potential of a disk on axis: ring integral
sig, eps0 = POS("sigma"), POS("eps0"); zz = POS("z")
sym_ok("Q26", sp.integrate(sig * 2 * sp.pi * r / (4 * sp.pi * eps0 * sp.sqrt(r**2 + zz**2)), (r, 0, R)))
# Q27 semicircle field at centre: numeric Coulomb integration
def q27(Q, eps0, R):
    lam = Q / (math.pi * R)
    return quad(lambda t: lam * R / (4 * math.pi * eps0 * R**2) * math.sin(t), 0, math.pi, epsabs=0, epsrel=1e-13)[0]
num_ok("Q27", q27)
# Q28/Q29 Biot-Savart, full vector cross products
def bs(path, a_, b_, mu0, Ic, P0=np.zeros(3)):
    def dB(s):
        p, dl = path(s); rv = P0 - p
        return np.cross(dl, rv)[2] / np.linalg.norm(rv)**3
    return mu0 * Ic / (4 * math.pi) * quad(dB, a_, b_, epsabs=0, epsrel=1e-12, limit=500)[0]
def q28(mu0, Ic, a):
    tot = 0
    for k in range(4):   # four sides, counter-clockwise, centred on the origin
        c, s_ = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        def path(u, c=c, s_=s_):
            p = np.array([a / 2, u, 0]); dl = np.array([0, 1, 0])
            Rm = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]]); return Rm @ p, Rm @ dl
        tot += bs(path, -a / 2, a / 2, mu0, Ic)
    return abs(tot)
num_ok("Q28", q28)
def q29(mu0, Ic, R):
    Lw = 1e5 * R
    arc = bs(lambda t: (np.array([R * math.cos(t), R * math.sin(t), 0]), np.array([-R * math.sin(t), R * math.cos(t), 0])), -math.pi / 2, math.pi / 2, mu0, Ic)
    top = bs(lambda u: (np.array([-u, R, 0]), np.array([-1, 0, 0])), 0, Lw, mu0, Ic)
    bot = bs(lambda u: (np.array([u, -R, 0]), np.array([1, 0, 0])), -Lw, 0, mu0, Ic)
    return abs(arc + top + bot)
num_ok("Q29", q29, 1e-5)
# Q30 two layers in series; Q31 charge sharing
A, dg, kap, C1, C2, V = POS("A"), POS("dg"), POS("kappa"), POS("C1"), POS("C2"), POS("V")
sym_ok("Q30", 1 / (1 / (eps0 * A / (dg / 2)) + 1 / (kap * eps0 * A / (dg / 2))))
Vf = C1 * V / (C1 + C2)
sym_ok("Q31", C1 * V**2 / 2 - (C1 + C2) * Vf**2 / 2)
# Q32-Q34 integrals, Q35-Q36 sums
xp = POS("x")
sym_ok("Q32", sp.integrate(xp**3 * sp.exp(-a * xp**2), (xp, 0, sp.oo)))
sym_ok("Q33", sp.integrate(xp * sp.exp(-a * xp) * sp.sin(b * xp), (xp, 0, sp.oo), conds="none"))
sym_ok("Q34", sp.integrate(1 / (xp**2 + a**2)**2, (xp, 0, sp.oo)))
kk, nI = sp.Symbol("kk", integer=True, positive=True), sp.Symbol("n", integer=True, positive=True)
for pid, summand in (("Q35", kk * 2**kk), ("Q36", kk * (kk + 1))):
    S_ = sp.summation(summand, (kk, 1, nI))
    res[pid] = ("symbolic", sp.simplify(S_ - REF[pid][0].subs(POS("n"), nI)) == 0)
# Q37 drilled sphere: shells of the remaining solid; Q38 paraboloid surface
aa = POS("a")
sym_ok("Q37", sp.integrate(2 * sp.pi * r * 2 * sp.sqrt(R**2 - r**2), (r, aa, R)))
c_, Hh = POS("c"), POS("H")
rmax = sp.sqrt(Hh / c_)
sym_ok("Q38", sp.integrate(2 * sp.pi * r * sp.sqrt(1 + (2 * c_ * r)**2), (r, 0, rmax)))
# Q39 Markov chain: states = current run length; exact linear solve for n = 1..12
ok39 = True
for n in range(1, 13):
    E = sp.symbols(f"E0:{n}")
    eqs = [sp.Eq(E[i], 1 + sp.Rational(1, 2) * (E[i + 1] if i + 1 < n else 0) + sp.Rational(1, 2) * E[0]) for i in range(n)]
    ok39 &= sp.solve(eqs, E)[E[0]] == 2**(n + 1) - 2
res["Q39"] = ("exact for n = 1..12 (integers are the meaningful domain)", ok39)
# Q40 probability by numerical double integral
num_ok("Q40", lambda Lseg, dd: dblquad(lambda yy, xx: 1.0 / Lseg**2, 0, Lseg, lambda xx: max(0, xx - dd), lambda xx: min(Lseg, xx + dd), epsabs=0, epsrel=1e-12)[0], 1e-8)
# Q41 conical funnel drain: simulate A(h) dh/dt = -ah sqrt(2 g h)
def q41(phi, ah, H, g):   # separate the ODE A(h) dh/dt = -ah sqrt(2 g h) and integrate dt over h numerically
    return quad(lambda h: math.pi * (h * math.tan(phi))**2 / (ah * math.sqrt(2 * g * h)), 0, H, epsabs=0, epsrel=1e-13)[0]
num_ok("Q41", q41, 1e-5)
# Q42 pressure integrated over a semicircle below the surface
rho = POS("rho"); depth = POS("depth")
sym_ok("Q42", sp.integrate(rho * g * depth * 2 * sp.sqrt(R**2 - depth**2), (depth, 0, R)))
# Q43/Q44 vis-viva and Kepler's third law
GM, r1, r2 = POS("GM"), POS("r1"), POS("r2")
sym_ok("Q43", sp.sqrt(GM * (2 / r1 - 2 / (r1 + r2))) - sp.sqrt(GM / r1))
sym_ok("Q44", sp.pi * sp.sqrt(((r1 + r2) / 2)**3 / GM))

bad = []
for pid, *_ in P:
    rr_ = res.get(pid, ("MISSING", False)); print(pid, *rr_)
    if not rr_[1]: bad.append(pid)
print("ALL VERIFIED" if not bad else f"FAILED/MISSING: {bad}")
