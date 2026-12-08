"""C4: exact impossibility certificates for affine generator families vs. letting
repair() exhaust the generator.  Ground truth by brute-force enumeration.  (PREREG.md)"""
import itertools, json, sys, time
from fractions import Fraction
import numpy as np
from gvr import Generator, ReferenceVerifier, repair

def rref_solve(A, b):
    """Exact: returns (consistent, rank, unique_solution_or_None) for A a = b over Q."""
    m, k = len(A), len(A[0])
    M = [[Fraction(x) for x in row] + [Fraction(bi)] for row, bi in zip(A, b)]
    piv, r = [], 0
    for c in range(k + 1):
        p = next((i for i in range(r, m) if M[i][c] != 0), None)
        if p is None: continue
        if c == k: return False, r, None             # pivot in augmented column: inconsistent
        M[r], M[p] = M[p], M[r]
        M[r] = [x / M[r][c] for x in M[r]]
        for i in range(m):
            if i != r and M[i][c] != 0:
                f = M[i][c]; M[i] = [a - f * bb for a, bb in zip(M[i], M[r])]
        piv.append(c); r += 1
        if r == m: break
    if any(all(M[i][j] == 0 for j in range(k)) and M[i][k] != 0 for i in range(r, m)):
        return False, r, None
    if r < k: return True, r, None
    sol = [Fraction(0)] * k
    for i, c in enumerate(piv): sol[c] = M[i][k]
    return True, r, sol

def certify(Bx, resid, box):
    """IMPOSSIBLE (with reason) / None (undetermined). Sound by construction."""
    ok, rank, sol = rref_solve(Bx, resid)
    if not ok: return "out_of_span"
    if sol is not None and any(s.denominator != 1 or abs(s) > box for s in sol):
        return "unique_solution_outside_generator"
    return None

def instance(rng, k, m, box, kind):
    xs = rng.choice(np.arange(-9, 10), m, replace=False)
    Bx = np.stack([xs ** j for j in range(k)], 1).astype(int)         # polynomial basis
    if kind.startswith("rank_deficient"):
        Bx[:, -1] = Bx[:, 0] + Bx[:, 1]
    f0 = rng.integers(-5, 6, m)
    a = rng.integers(-box, box + 1, k)
    t = f0 + Bx @ a
    if kind == "out_of_span": t = t + rng.integers(1, 4, m) * rng.choice([-1, 1], m)
    if kind == "outside_box": a2 = a.copy(); a2[rng.integers(k)] = box + rng.integers(1, 4); t = f0 + Bx @ a2
    if kind == "rank_deficient_outside_box":     # in span, but maybe no in-box integer solution
        a2 = a.copy(); a2[0] = box + 2 + rng.integers(0, 3); a2[1] = -box - 2 - rng.integers(0, 3); t = f0 + Bx @ a2
    if kind == "fractional":                                          # needs a half-integer coefficient
        t = 2 * t + Bx[:, rng.integers(k)]; f0 = 2 * f0; Bx = 2 * Bx
    return xs, Bx, f0, t

def brute(Bx, f0, t, box, k):
    A = np.array(list(itertools.product(range(-box, box + 1), repeat=k)))
    return bool(((A @ Bx.T + f0) == t).all(1).any())

class Grid(Generator):
    def __init__(self, k, box): self.k, self.box = k, box
    def propose(self, buggy, ce):
        yield from itertools.product(range(-self.box, self.box + 1), repeat=self.k)

if __name__ == '__main__':
    rows = []
    for k, box, n_inst in ((3, 3, 480), (5, 3, 120)):
        m = k + 3
        for s in range(n_inst):
            rng = np.random.default_rng(s)
            kind = ["possible", "out_of_span", "outside_box", "fractional", "rank_deficient", "rank_deficient_outside_box"][s % 6]
            xs, Bx, f0, t = instance(rng, k, m, box, kind)
            truth_possible = brute(Bx, f0, t, box, k)
            t0 = time.perf_counter(); cert = certify(Bx.tolist(), (t - f0).tolist(), box); t_cert = time.perf_counter() - t0
            rec = {"k": k, "kind": kind, "truth_possible": truth_possible, "cert": cert, "t_cert": t_cert}
            if True:                                        # time repair() on a subset
                pts = list(range(m))
                v = ReferenceVerifier(lambda i: int(t[i]), lambda a, i: int(f0[i] + Bx[i] @ np.array(a)),
                                      lambda n: pts, n=m)
                t0 = time.perf_counter(); res = repair(tuple([box + 1] * k), Grid(k, box), v, budget=10 ** 9)
                rec.update(t_repair=time.perf_counter() - t0, repair_tries=res.tries, repair_fixed=res.fixed)
                assert res.fixed == truth_possible
            rows.append(rec)
        print(f"k={k} done"); sys.stdout.flush()

    false_cert = sum(1 for r in rows if r["cert"] and r["truth_possible"])
    imp = [r for r in rows if not r["truth_possible"]]
    by_kind = {}
    for r in rows:
        d = by_kind.setdefault(f"k{r['k']}_{r['kind']}", {"n": 0, "impossible": 0, "certified": 0})
        d["n"] += 1; d["impossible"] += not r["truth_possible"]; d["certified"] += bool(r["cert"])
    timed = [r for r in rows if "t_repair" in r and not r["truth_possible"]]
    summary = {
        "instances": len(rows), "false_certificates": false_cert, "soundness": 1 - false_cert / max(1, sum(r["truth_possible"] for r in rows)),
        "impossible_instances": len(imp), "certified": sum(bool(r["cert"]) for r in imp),
        "completeness": sum(bool(r["cert"]) for r in imp) / len(imp),
        "by_kind": by_kind,
        "median_cert_ms": 1e3 * float(np.median([r["t_cert"] for r in rows])),
        "median_repair_exhaust_ms_k3": 1e3 * float(np.median([r["t_repair"] for r in timed if r["k"] == 3])),
        "median_repair_exhaust_ms_k5": 1e3 * float(np.median([r["t_repair"] for r in timed if r["k"] == 5])),
    }
    summary["C4_add"] = summary["false_certificates"] == 0 and summary["completeness"] >= 0.5
    print(json.dumps(summary, indent=1))
    json.dump({"summary": summary, "rows": rows}, open("results/c4.json", "w"), indent=1, default=str)
