"""Study 3: real model errors (see PREREG3.md, written before any answer was collected).
Usage: python study3.py answers3/*.json   (each file: {"run": name, "model": m, "answers": {pid: expr}})
Writes study3_rows.json and study3_results.json. Every check is timed, for the cost analysis."""
import json, math, random, signal, sys, time
import mpmath as mp
import sympy as sp
from scipy.stats import beta as _beta
import importlib, os
PROBMOD = importlib.import_module(os.environ.get("PROBLEMS", "problems3"))   # study 4: PROBLEMS=problems4 OUT=study4
P, parse = PROBMOD.P, PROBMOD.parse
OUT = os.environ.get("OUT", "study3")

mp.mp.dps = 40
TOL, TOL_EX, TOL_LIM = 5e-3, 5e-3, 1e-3
PROB = {p[0]: dict(text=p[1], syms=p[2], ref=parse(p[3], p[2]), cons=p[4], limits=p[5]) for p in P}

class DimError(Exception): pass          # a genuine dimensional inconsistency: counts as a catch
class Undecidable(Exception): pass       # the units checker cannot decide: never counted as a catch
DIMLESS = (0, 0, 0, 0)
def dims(e, D):
    if e.is_Number or e in (sp.pi, sp.E): return DIMLESS
    if e.is_Symbol:
        if e.name not in D: raise Undecidable(f"unknown symbol {e}")
        return D[e.name]
    if e.is_Add:
        s = {dims(a, D) for a in e.args}
        if len(s) != 1: raise DimError("unlike terms added")
        return s.pop()
    if e.is_Mul:
        return tuple(sum(c) for c in zip(*(dims(a, D) for a in e.args)))
    if e.is_Pow:
        b, ex = e.args
        if dims(ex, D) != DIMLESS: raise DimError("dimensional exponent")
        db = dims(b, D)
        if db == DIMLESS: return DIMLESS
        if ex.is_Number: return tuple(sp.Rational(c) * ex for c in db)
        raise DimError("symbolic exponent of a dimensional base")
    if isinstance(e, sp.Abs): return dims(e.args[0], D)
    if isinstance(e, (sp.sin, sp.cos, sp.tan, sp.asin, sp.acos, sp.atan, sp.sinh, sp.cosh, sp.tanh, sp.asinh,
                      sp.acosh, sp.atanh, sp.exp, sp.log, sp.elliptic_k, sp.elliptic_e)):
        for a in e.args:
            if dims(a, D) != DIMLESS: raise DimError(f"{e.func} of a dimensional quantity")
        return DIMLESS
    raise Undecidable(f"no dimension rule for {e.func}")

def merge_logs(e):
    """log(a) - log(b) -> log(a/b) for unit-coefficient log terms only. (logcombine(force=True) also pulls
    coefficients into exponents, u*log(x) -> log(x**u), which made the units check reject correct answers.)"""
    if not e.args: return e
    e = e.func(*[merge_logs(a) for a in e.args])
    if not e.is_Add: return e
    arg, rest, n = sp.Integer(1), [], 0
    for t in e.args:
        if isinstance(t, sp.log): arg *= t.args[0]; n += 1
        elif t.is_Mul and len(t.args) == 2 and t.args[0] == -1 and isinstance(t.args[1], sp.log): arg /= t.args[1].args[0]; n += 1
        else: rest.append(t)
    return e if n < 2 else sp.Add(*rest, sp.log(arg), evaluate=False)

def lam(expr, names):
    f = sp.lambdify([sp.Symbol(n, positive=True) for n in names], expr, "mpmath")
    def call(vals):
        try:
            v = mp.mpc(f(*[mp.mpf(vals[n]) for n in names]))
            if abs(v.imag) > mp.mpf("1e-12") * max(1, abs(v.real)) or not mp.isfinite(v.real): return None
            return v.real
        except (ValueError, ZeroDivisionError, OverflowError, TypeError, AttributeError):
            return None
    return call
def rel(a, b):
    if a is None: return math.inf
    return float(abs(a - b) / abs(b))
def ok_cons(pid, vals): return PROB[pid]["cons"] is None or eval(PROB[pid]["cons"], {"math": math}, dict(vals))
def sample(pid, rng, which):   # which = 2 (typical) or 3 (full)
    syms = PROB[pid]["syms"]
    while True:
        vals = {s: rng.uniform(*syms[s][which]) for s in syms}
        if ok_cons(pid, vals): return vals
def round_sf(x, lo, hi):
    """Roundest value (fewest significant figures) that stays inside the regime."""
    for sf in range(1, 6):
        r = float(f"{x:.{sf}g}")
        if lo <= r <= hi: return r
    return x
def examples(pid):
    """Two worked examples at round (1 s.f.) in-regime values; quantile patterns are fixed in advance."""
    syms, out = PROB[pid]["syms"], []
    for q in ((0.5, 0.3), (0.25, 0.75), (0.75, 0.25), (0.3, 0.5), (0.9, 0.1), (0.1, 0.9)):
        vals = {}
        for i, s in enumerate(syms):
            lo, hi = syms[s][2]
            vals[s] = lo if lo == hi else round_sf(lo + q[i % 2] * (hi - lo), lo, hi)
        if ok_cons(pid, vals) and vals not in out: out.append(vals)
        if len(out) == 2: return out
    # fallback (study 6): three-way quantile patterns, used only when the two-way ones cannot meet a constraint,
    # so studies 3 and 4 reproduce exactly
    for q in ((0.5, 0.3, 0.8), (0.3, 0.8, 0.5), (0.8, 0.5, 0.3), (0.2, 0.6, 0.9)):
        vals = {}
        for i, s_ in enumerate(syms):
            lo, hi = syms[s_][2]
            vals[s_] = lo if lo == hi else round_sf(lo + q[i % 3] * (hi - lo), lo, hi)
        if ok_cons(pid, vals) and vals not in out: out.append(vals)
        if len(out) == 2: return out
    raise AssertionError(pid)

def agree_on(f1, f2, pts, tol=TOL):
    for v in pts:
        b = f2(v)
        if b is None or b == 0: continue
        if rel(f1(v), b) > tol: return False
    return True

class Timeout(Exception): pass
def _alarm(*_): raise Timeout()
signal.signal(signal.SIGALRM, _alarm)

def check_answer(pid, ans):
    pr = PROB[pid]; names = list(pr["syms"]); D = {s: pr["syms"][s][1] for s in names}
    fr, fa = lam(pr["ref"], names), lam(ans, names)
    out, cost = {}, {}
    # ground truth: 2000 full-domain points
    rng = random.Random(1000 + int(pid[1:])); gt = [sample(pid, rng, 3) for _ in range(2000)]
    errs = [rel(fa(v), fr(v)) for v in gt if fr(v) not in (None, 0)]
    out["max_rel_err"] = max(errs); out["error"] = out["max_rel_err"] > TOL
    t = time.perf_counter()
    try: out["units"] = dims(merge_logs(ans), D) == dims(pr["ref"], D); out["units_note"] = ""   # log(a)-log(b) is fine
    except DimError as e: out["units"] = False; out["units_note"] = str(e)
    except Undecidable as e: raise RuntimeError(f"{pid}: units undecidable for {ans}: {e}")
    cost["units"] = time.perf_counter() - t
    t = time.perf_counter()
    if pr["limits"]:
        ok = True; rng = random.Random(7)
        for par, target, expected in pr["limits"]:
            fe = lam(parse(expected, names), names)
            lo = pr["syms"][par][2][0] or 1.0
            for _ in range(5):
                v = sample(pid, rng, 2); base = fa(dict(v))
                if target == 0: v[par] = lo * 1e-7
                elif target == "oo": v[par] = pr["syms"][par][2][1] * 1e7
                elif isinstance(target, (int, float)): v[par] = target * (1 + 1e-7)
                else: v[par] = float(lam(parse(target, names), names)(v))
                e_ = fe(v)
                if e_ == 0:   # limit is zero: the answer must vanish relative to its in-regime size
                    av = fa(v)
                    if av is None or base is None or abs(av) > TOL_LIM * abs(base): ok = False
                elif e_ is None or rel(fa(v), e_) > TOL_LIM: ok = False
        out["limits"] = ok
    else: out["limits"] = None
    cost["limits"] = time.perf_counter() - t
    t = time.perf_counter()
    out["examples"] = all(rel(fa(v), fr(v)) <= TOL_EX for v in examples(pid)); cost["examples"] = time.perf_counter() - t
    t = time.perf_counter(); rng = random.Random(12)
    out["typical"] = agree_on(fa, fr, [sample(pid, rng, 2) for _ in range(200)]); cost["typical"] = time.perf_counter() - t
    t = time.perf_counter(); rng = random.Random(13)
    out["full"] = agree_on(fa, fr, [sample(pid, rng, 3) for _ in range(200)]); cost["full"] = time.perf_counter() - t
    t = time.perf_counter(); signal.alarm(20)
    try: out["symbolic"] = sp.simplify(ans - pr["ref"]) == 0; out["symbolic_note"] = ""
    except Timeout: out["symbolic"] = False; out["symbolic_note"] = "timeout"
    finally: signal.alarm(0)
    cost["symbolic"] = time.perf_counter() - t
    out["cost"] = cost
    return out

def cp(k, n, a=0.05):
    if n == 0: return (None, None)
    lo = 0.0 if k == 0 else _beta.ppf(a / 2, k, n - k + 1); hi = 1.0 if k == n else _beta.ppf(1 - a / 2, k + 1, n - k)
    return (float(lo), float(hi))

def main(files):
    runs = [json.load(open(f)) for f in files]
    rows, parsed = [], {}
    for r in runs:
        for pid in PROB:
            txt = r["answers"].get(pid)
            row = dict(run=r["run"], model=r["model"], pid=pid, answer=txt)
            try:
                e = parse(txt, PROB[pid]["syms"])
                extra = {s.name for s in e.free_symbols} - set(PROB[pid]["syms"])
                if extra: raise ValueError(f"undefined symbols {extra}")
                parsed[(r["run"], pid)] = e; row["format_ok"] = True
            except Exception as ex:
                row["format_ok"] = False; row["format_note"] = str(ex)[:200]
            rows.append(row)
    for row in rows:
        if row["format_ok"]:
            row.update(check_answer(row["pid"], parsed[(row["run"], row["pid"])]))
            print(row["run"], row["pid"], "WRONG" if row["error"] else "ok", f"{row['max_rel_err']:.3g}", flush=True)
    # consensus and shared errors
    for row in rows:
        if not row["format_ok"]: continue
        pid = row["pid"]; names = list(PROB[pid]["syms"]); rng = random.Random(21)
        pts = [sample(pid, rng, 3) for _ in range(50)]; fa = lam(parsed[(row["run"], pid)], names)
        others = [o for o in rows if o["pid"] == pid and o["run"] != row["run"] and o["format_ok"]]
        same = [o for o in others if agree_on(fa, lam(parsed[(o["run"], pid)], names), pts)]
        row["consensus"] = len(same) == len(others)
        row["shared_with"] = [o["run"] for o in same if o["error"]] if row["error"] else []
        row["agrees_with"] = [o["run"] for o in same]
    # majority vote (added for study 6): an answer passes if its agreement class is the unique largest
    for row in rows:
        if not row["format_ok"]: row["majority"] = None; continue
        peers = [o for o in rows if o["pid"] == row["pid"] and o["format_ok"]]
        size = {o["run"]: 1 + len(o["agrees_with"]) for o in peers}
        mine = size[row["run"]]
        rivals = {size[o["run"]] for o in peers if o["run"] != row["run"] and o["run"] not in row["agrees_with"]}
        row["majority"] = all(mine > k for k in rivals)
    json.dump(rows, open(f"{OUT}_rows.json", "w"), indent=1, default=str)

    ok = [q for q in rows if q["format_ok"]]; wrong = [q for q in ok if q["error"]]; right = [q for q in ok if not q["error"]]
    checks = ["units", "limits", "consensus", "majority", "examples", "typical", "full", "symbolic"]
    R = dict(answers=len(rows), format_failures=len(rows) - len(ok), wrong=len(wrong), right=len(right))
    R["by_model"] = {}
    for mname in sorted({q["model"] for q in rows}):
        a = [q for q in ok if q["model"] == mname]; w = [q for q in a if q["error"]]
        R["by_model"][mname] = dict(answers=len(a), wrong=len(w), rate=len(w) / len(a), ci=cp(len(w), len(a)))
    R["catch"], R["false_alarm"] = {}, {}
    for c in checks:
        app = [q for q in wrong if q[c] is not None]; k = sum(not q[c] for q in app)
        R["catch"][c] = dict(k=k, n=len(app), rate=k / len(app) if app else None, ci=cp(k, len(app)))
        appr = [q for q in right if q[c] is not None]; k2 = sum(not q[c] for q in appr)
        R["false_alarm"][c] = dict(k=k2, n=len(appr), rate=k2 / len(appr) if appr else None, ci=cp(k2, len(appr)))
    def any_of(q, cs): return any(q[c] is False for c in cs)
    reffree = ["units", "limits", "consensus"]
    k3 = sum(any_of(q, reffree) for q in wrong); fa3 = sum(any_of(q, reffree) for q in right)
    shared = sum(bool(q["shared_with"]) for q in wrong)
    R["H"] = {
        "H1": dict(stat=R["catch"]["units"]["rate"], thr="<=0.30", ci=R["catch"]["units"]["ci"]),
        "H2": dict(stat=R["catch"]["examples"]["rate"], thr=">=0.90", ci=R["catch"]["examples"]["ci"]),
        "H3": dict(stat=k3 / len(wrong) if wrong else None, thr=">=0.70", ci=cp(k3, len(wrong)), false_alarms=f"{fa3}/{len(right)}"),
        "H4": dict(stat=shared / len(wrong) if wrong else None, thr=">=0.10", ci=cp(shared, len(wrong))),
        "H5": dict(stat=R["false_alarm"]["symbolic"]["rate"], thr="<=0.10", ci=R["false_alarm"]["symbolic"]["ci"]),
        "H6": {m: R["by_model"][m]["rate"] for m in R["by_model"]},
        "majority": dict(catch=R["catch"]["majority"], false_alarm=R["false_alarm"]["majority"]),
        "ref_free_with_majority": dict(k=sum(any(q[c] is False for c in ["units", "limits", "majority"]) for q in wrong), n=len(wrong),
                                       fa=sum(any(q[c] is False for c in ["units", "limits", "majority"]) for q in right), fa_n=len(right)),
    }
    R["mean_cost_s"] = {c: sum(q["cost"][c] for q in ok) / len(ok) for c in ["units", "limits", "examples", "typical", "full", "symbolic"]}
    json.dump(R, open(f"{OUT}_results.json", "w"), indent=1)
    print(json.dumps({k: R[k] for k in ["answers", "format_failures", "wrong", "right", "by_model", "H"]}, indent=1))

if __name__ == "__main__":
    main(sys.argv[1:])
