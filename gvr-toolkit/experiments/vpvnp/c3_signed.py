"""C3: do signed relations pin better than tallies (analogy A), or does the verifier's
invariance group decide (alternative B)?  Plus: does a structured-transform probe find
survivors the toolkit's local-mutation gate misses?  (see PREREG.md)"""
import itertools, json, math
import numpy as np
from gvr import Verdict, Verifier, gate
from gvr.domains import physics as P

# ------------------------------------------------------------- part 1: synthetic, exact
def accepted_counts(d, m, seed):
    r = np.random.default_rng(seed)
    while True:
        cstar = r.integers(-3, 4, d)
        if cstar.any(): break
    xs = r.choice(np.arange(-5, 6), m, replace=False)
    Phi = np.vander(xs, d, increasing=True)                    # m x d
    C = np.array(list(itertools.product(range(-3, 4), repeat=d)))  # all candidates
    F, Fs = C @ Phi.T, Phi @ cstar                               # (N,m), (m,)
    R = F - Fs
    acc = {
        "V_eq":   (R == 0).all(1),
        "V_sq":   (R ** 2).sum(1) == 0,
        "V_abs":  (np.abs(F) == np.abs(Fs)).all(1),
        "V_vote": (R == 0).sum(1) >= math.ceil(m / 2),
        "V_sum":  R.sum(1) == 0,
    }
    return {k: int(v.sum()) - 1 for k, v in acc.items()}       # wrong candidates accepted

part1 = {}
for d in (3, 4):
    for m in (3, 5, 8):
        rows = [accepted_counts(d, m, s) for s in range(50)]
        part1[f"d{d}_m{m}"] = {k: {"mean": float(np.mean([r[k] for r in rows])),
                                   "max": int(np.max([r[k] for r in rows]))} for k in rows[0]}
        part1[f"d{d}_m{m}"]["V_eq_equals_V_sq_all_seeds"] = all(r["V_eq"] == r["V_sq"] for r in rows)
        print(f"d={d} m={m}: " + "  ".join(f"{k}={part1[f'd{d}_m{m}'][k]['mean']:.1f}" for k in rows[0]))

# ------------------------------------------------------------- part 2: probe vs local gate
class CoeffVerifier(Verifier):
    tier = "synthetic"
    def __init__(self, kind, Phi, Fs): self.kind, self.Phi, self.Fs = kind, Phi, Fs
    def check(self, c):
        F = self.Phi @ np.asarray(c); R = F - self.Fs
        ok = {"V_eq": (R == 0).all(), "V_abs": (np.abs(F) == np.abs(self.Fs)).all(),
              "V_sum": R.sum() == 0}[self.kind]
        return Verdict(bool(ok))

local = lambda c: [(f"c{j}{s:+d}", c + s * np.eye(len(c), dtype=int)[j]) for j in range(len(c)) for s in (-1, 1)]
def structured(c):          # a fixed small transform library: sign flip, coefficient reversal, single-axis negation
    out = [("negate", -c), ("reverse", c[::-1].copy())]
    out += [(f"neg_axis{j}", c * np.where(np.arange(len(c)) == j, -1, 1)) for j in range(len(c))]
    return [(k, v) for k, v in out if not np.array_equal(v, c)]

part2 = {}
for kind in ("V_eq", "V_abs", "V_sum"):
    local_auto, probe_found, both = 0, 0, 0
    for s in range(200):
        r = np.random.default_rng(1000 + s); d, m = 4, 8
        cstar = r.integers(-3, 4, d)
        if not cstar.any(): cstar[0] = 1
        xs = r.choice(np.arange(-5, 6), m, replace=False); Phi = np.vander(xs, d, increasing=True)
        v = CoeffVerifier(kind, Phi, Phi @ cstar)
        g_local, g_struct = gate(cstar, v, local), gate(cstar, v, structured)
        la = g_local.decision == "AUTO_MERGE"; pf = len(g_struct.survivors) > 0
        local_auto += la; probe_found += pf; both += la and pf
    part2[kind] = {"instances": 200, "local_gate_AUTO_MERGE": local_auto,
                   "probe_found_survivor": probe_found, "missed_by_local_found_by_probe": both}
    print(kind, part2[kind])

# ------------------------------------------------------------- part 3: the shipped physics domain
traj0 = P.integrate(P.S0_TRUE, P.GM_TRUE, P.DT, P.NSTEP, P.rk4_step)
E0, L0 = P.energy(traj0, P.GM_TRUE)[0], P.angmom(traj0)[0]
class Conservation(Verifier):           # the domain's metamorphic tier as a Verifier over initial states
    tier = "metamorphic"
    def check(self, s0):
        t = P.integrate(np.asarray(s0, float), P.GM_TRUE, P.DT, 100, P.rk4_step)
        e, l = P.energy(t, P.GM_TRUE), P.angmom(t)
        return Verdict(bool(abs(e[0] - E0) < 1e-6 * abs(E0) and abs(l[0] - L0) < 1e-6 * abs(L0)
                            and np.ptp(e) < 1e-6 * abs(E0)))
def rot(s, th):
    c, si = math.cos(th), math.sin(th); x, y, vx, vy = s
    return np.array([c*x - si*y, si*x + c*y, c*vx - si*vy, si*vx + c*vy])
local_phys = lambda s: [(f"s{j}{d:+g}", s + d * np.eye(4)[j]) for j in range(4) for d in (-0.01, 0.01)]
struct_phys = lambda s: ([(f"rot{k*30}", rot(s, math.radians(k * 30))) for k in range(1, 12)]
                         + [("reflect_x", s * np.array([1, -1, 1, -1])), ("time_reverse", s * np.array([1, 1, -1, -1]))])
V = Conservation()
gl, gs = gate(P.S0_TRUE, V, local_phys), gate(P.S0_TRUE, V, struct_phys)
part3 = {"local_gate": [gl.decision, gl.killed, gl.total], "probe": [gs.decision, gs.killed, gs.total],
         "probe_survivors": [l for l, _ in gs.survivors]}
print("physics conservation:", part3)

json.dump({"part1": part1, "part2": part2, "part3": part3}, open("results/c3.json", "w"), indent=1)
