"""Study 5: numerical code written by models, judged by checks grouped by source of truth (PREREG5.md).
Usage: python study5.py OUT runs/*.py   (each file: a module defining the 29 functions; the run name is the
file stem, the model is the part before the first '-'). Candidate code runs only in a separate interpreter
(sandbox5.py, python -I) with a time limit. Writes OUT_rows.json and OUT_results.json."""
import json, math, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import mpmath as mp
from scipy.stats import beta as _beta
from problems5 import P

mp.mp.dps = 60
N_GT, N_TYP, N_FULL, N_REL, N_INC = 3000, 200, 200, 50, 100
TIMEOUT = 300
HERE = os.path.dirname(os.path.abspath(__file__))

def cp(k, n, a=0.05):
    if n == 0: return (None, None)
    return (0.0 if k == 0 else float(_beta.ppf(a / 2, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(1 - a / 2, k + 1, n - k)))

def plan(p):
    """Every point a candidate is evaluated at, by purpose. Seeds fixed so every run sees the same points."""
    i = P.index(p); pl = {}
    r = random.Random(5000 + i); pl["gt"] = [p["full"](r) for _ in range(N_GT)] + list(p["edge"])
    pl["examples"] = list(p["examples"]); pl["edge"] = list(p["edge"])
    r = random.Random(6000 + i); pl["typical"] = [p["typ"](r) for _ in range(N_TYP)]
    r = random.Random(7000 + i); pl["full"] = [p["full"](r) for _ in range(N_FULL)]
    pl["rels"] = []
    for j, (name, base, pts, comb) in enumerate(p["rels"]):
        r = random.Random(8000 + 10 * i + j); bases = [base(r) for _ in range(N_REL)]
        pl["rels"].append([(b, pts(b)) for b in bases])
    pl["limits"] = [list(pts) for _, pts, _ in p["limits"]]
    if p["sanity"].get("increasing"):
        r = random.Random(9000 + i); pl["inc"] = sorted(p["full"](r) for _ in range(N_INC))
    else: pl["inc"] = []
    return pl

REFCACHE = {}
def refs(p, pts):
    out = []
    for pt in pts:
        key = (p["name"], pt)
        if key not in REFCACHE: REFCACHE[key] = p["ref"](*pt)
        out.append(REFCACHE[key])
    return out

def run_sandbox(path, func, points):
    req = json.dumps({"path": path, "func": func, "points": [list(q) for q in points]})
    try:
        cp_ = subprocess.run([sys.executable, "-I", os.path.join(HERE, "sandbox5.py")], input=req, capture_output=True, text=True, timeout=TIMEOUT)
        res = json.loads(cp_.stdout)
    except subprocess.TimeoutExpired:
        return None, "timeout"
    except Exception as e:
        return None, f"harness: {e}"
    if "fatal" in res: return None, res["fatal"]
    return res["results"], ""

def ok_val(res, exact, tol):
    st, v = res
    if st != "ok" or not math.isfinite(v): return False
    return abs(mp.mpf(v) - exact) <= tol

def all_points(p, pl):
    """The flat list of points sent to the sandbox, and the index of each purpose within it."""
    allpts = []
    def add(lst):
        idx = list(range(len(allpts), len(allpts) + len(lst))); allpts.extend(lst); return idx
    ig, ie, iy, ix, ied = add(pl["gt"]), add(pl["examples"]), add(pl["typical"]), add(pl["full"]), add(pl["edge"])
    irel = [[add(pts) for _, pts in group] for group in pl["rels"]]
    ilim = [add(pts) for pts in pl["limits"]]; iinc = add(pl["inc"])
    return allpts, (ig, ie, iy, ix, ied, irel, ilim, iinc)

def judge(p, pl, sandbox_out):
    """All high-precision arithmetic happens here, in the main thread: mpmath's precision is global, and
    computing references inside worker threads let one thread's temporary precision leak into another."""
    allpts, (ig, ie, iy, ix, ied, irel, ilim, iinc) = all_points(p, pl)
    res, note = sandbox_out
    row = dict(pid=p["name"], control=p["control"], note=note)
    if res is None:   # nothing evaluated: every check that runs the function fails, as does the ground truth
        row.update(error=True, first_fail=note, **{c: False for c in ["examples", "typical", "full", "edge", "relations", "limits", "sanity"]})
        if not p["limits"]: row["limits"] = None
        if not p["rels"]: row["relations"] = None
        row["outputs_full"] = None
        return row
    def passes(idx, pts):
        ex = refs(p, pts)
        for k, (i, e) in enumerate(zip(idx, ex)):
            if not ok_val(res[i], e, p["tol"](pts[k], e)): return False, pts[k]
        return True, None
    gt_ok, where = passes(ig, pl["gt"]); row["error"] = not gt_ok; row["first_fail"] = repr(where) if where else ""
    if not gt_ok:
        bad = sum(1 for k, i in enumerate(ig) if not ok_val(res[i], refs(p, [pl["gt"][k]])[0], p["tol"](pl["gt"][k], refs(p, [pl["gt"][k]])[0])))
        row["gt_fail_fraction"] = bad / len(ig)
    row["examples"] = passes(ie, pl["examples"])[0]; row["typical"] = passes(iy, pl["typical"])[0]
    row["full"] = passes(ix, pl["full"])[0]; row["edge"] = passes(ied, pl["edge"])[0]
    # reference-free: relations
    if p["rels"]:
        ok = True
        for (name, base, pts, comb), group, idxs in zip(p["rels"], pl["rels"], irel):
            for (b, _), idx in zip(group, idxs):
                vals = [res[i] for i in idx]
                if any(s != "ok" or not math.isfinite(v) for s, v in vals): ok = False; break
                l, rr = comb([v for _, v in vals], b)
                if not (math.isfinite(l) and math.isfinite(rr)) or abs(l - rr) > p["rel_rtol"] * max(abs(l), abs(rr)) + p["rel_abs"](b): ok = False; break
            if not ok: break
        row["relations"] = ok
    else: row["relations"] = None
    # reference-free: known limits
    if p["limits"]:
        ok = True
        for (name, pts, approx), idx in zip(p["limits"], ilim):
            for pt, i in zip(pts, idx):
                a = approx(*pt); s, v = res[i]
                if s != "ok" or not math.isfinite(v) or abs(mp.mpf(v) - a) > 1e-8 * abs(a): ok = False
        row["limits"] = ok
    else: row["limits"] = None
    # reference-free: sanity (finite floats everywhere it was run, sign, bounds, monotonicity)
    san = p["sanity"]; ok = True
    for pts, idx in ((pl["typical"], iy), (pl["full"], ix), (pl["edge"], ied)):
        for pt, i in zip(pts, idx):
            s, v = res[i]
            if s != "ok" or not math.isfinite(v): ok = False; break
            if san.get("positive") and not v > 0: ok = False; break
            if "bounds" in san:
                lo, hi = san["bounds"](pt)
                if not (lo <= v <= hi): ok = False; break
        if not ok: break
    if ok and san.get("increasing"):
        vs = [res[i] for i in iinc]
        if any(s != "ok" for s, _ in vs): ok = False
        else:
            vv = [v for _, v in vs]
            ok = all(b >= a - 1e-12 * abs(a) for a, b in zip(vv, vv[1:]))
    row["sanity"] = ok
    row["outputs_full"] = [res[i] for i in ix]
    return row

def consensus(rows_by_run, p_name, prob):
    """Any-disagreement consensus and majority vote across runs, on the 200 full-domain points."""
    runs = [r for r in rows_by_run if rows_by_run[r][p_name]["outputs_full"] is not None]
    def same(a, b):
        A, B = rows_by_run[a][p_name]["outputs_full"], rows_by_run[b][p_name]["outputs_full"]
        for (sa, va), (sb, vb) in zip(A, B):
            if sa != sb: return False
            if sa == "ok":
                if not (math.isfinite(va) and math.isfinite(vb)):
                    if not (va == vb): return False
                elif abs(va - vb) > 10 * prob["rel_rtol"] * max(abs(va), abs(vb)) + 1e-300: return False
        return True
    classes = []
    for r in runs:
        for c in classes:
            if same(r, c[0]): c.append(r); break
        else: classes.append([r])
    top = max((len(c) for c in classes), default=0); plural = [c for c in classes if len(c) == top]
    for r in rows_by_run:
        row = rows_by_run[r][p_name]
        if r not in runs: row["consensus"] = False; row["majority"] = False; continue
        mine = next(c for c in classes if r in c)
        row["consensus"] = len(classes) == 1
        row["majority"] = len(plural) == 1 and mine is plural[0]
        row["shared_with"] = [o for o in mine if o != r and rows_by_run[o][p_name]["error"]] if row["error"] else []

CHECKS = ["examples", "typical", "full", "edge", "relations", "limits", "sanity", "consensus", "majority"]
REF_FREE = ["relations", "limits", "sanity", "majority"]

def main(out, files):
    plans = {p["name"]: plan(p) for p in P}
    jobs = [(f, p) for f in files for p in P]
    pts = {p["name"]: all_points(p, plans[p["name"]])[0] for p in P}
    with ThreadPoolExecutor(8) as ex:   # threads only wait on sandbox subprocesses; no mpmath in threads
        outs = list(ex.map(lambda fp: run_sandbox(os.path.abspath(fp[0]), fp[1]["name"], pts[fp[1]["name"]]), jobs))
    results = [(f, judge(p, plans[p["name"]], o)) for (f, p), o in zip(jobs, outs)]
    by = {}
    for f, row in results:
        run = os.path.splitext(os.path.basename(f))[0]; row["run"] = run; row["model"] = run.split("-")[0]
        by.setdefault(run, {})[row["pid"]] = row
    for p in P: consensus(by, p["name"], p)
    rows = [row for run in by for row in by[run].values()]
    for row in rows: row.pop("outputs_full", None)
    json.dump(rows, open(f"{out}_rows.json", "w"), indent=1, default=str)
    W = [q for q in rows if q["error"]]; Rt = [q for q in rows if not q["error"]]
    R = dict(functions=len(rows), wrong=len(W), right=len(Rt))
    R["by_model"] = {m: dict(n=sum(q["model"] == m for q in rows), wrong=sum(q["model"] == m and q["error"] for q in rows)) for m in sorted({q["model"] for q in rows})}
    R["trap_vs_control"] = {k: dict(n=sum(q["control"] == c for q in rows), wrong=sum(q["control"] == c and q["error"] for q in rows)) for k, c in (("trap", False), ("control", True))}
    R["catch"] = {c: dict(k=sum(q[c] is False for q in W), n=sum(q[c] is not None for q in W)) for c in CHECKS}
    R["false_alarm"] = {c: dict(k=sum(q[c] is False for q in Rt), n=sum(q[c] is not None for q in Rt)) for c in CHECKS}
    k_ex = sum(q["examples"] for q in W); k_ty = sum(q["typical"] for q in W)
    k_fe = sum((not q["full"]) or (not q["edge"]) for q in W)
    k_rf = sum(any(q[c] is False for c in REF_FREE) for q in W); fa_rf = sum(any(q[c] is False for c in REF_FREE) for q in Rt)
    tr, co = R["trap_vs_control"]["trap"], R["trap_vs_control"]["control"]
    R["H"] = {"H1 examples miss >= 50%": dict(stat=k_ex / len(W) if W else None, ci=cp(k_ex, len(W))),
              "H2 typical tests miss >= 50%": dict(stat=k_ty / len(W) if W else None, ci=cp(k_ty, len(W))),
              "H3 full + edge catch >= 90%": dict(stat=k_fe / len(W) if W else None, ci=cp(k_fe, len(W))),
              "H4 reference-free catch >= 60%, false alarms <= 5%": dict(stat=k_rf / len(W) if W else None, ci=cp(k_rf, len(W)),
                                                                           fa=fa_rf / len(Rt) if Rt else None, fa_ci=cp(fa_rf, len(Rt))),
              "H5 trap error rate >= 3x control": dict(trap=tr["wrong"] / tr["n"] if tr["n"] else None, control=co["wrong"] / co["n"] if co["n"] else None),
              "H6 haiku > sonnet and opus": {m: v["wrong"] / v["n"] for m, v in R["by_model"].items()}}
    json.dump(R, open(f"{out}_results.json", "w"), indent=1)
    print(json.dumps({k: R[k] for k in ["functions", "wrong", "right", "by_model", "trap_vs_control", "catch", "false_alarm", "H"]}, indent=1))
    for q in sorted(W, key=lambda q: (q["run"], q["pid"])):
        print("WRONG", q["run"], q["pid"], q.get("first_fail", "")[:60], q.get("note", "")[:60], {c: q[c] for c in CHECKS})

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
