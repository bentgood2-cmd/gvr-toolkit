"""Post-hoc follow-ups (labelled as such): (1) how many random full-domain points the reference check needs,
from the fraction of points at which each real model error is exposed; (2) majority vote instead of
any-disagreement consensus. Writes followups_results.json."""
import json, os, random, math
import importlib
out = {}
for study, mod in (("study3", "problems3"), ("study4", "problems4")):
    os.environ["PROBLEMS"] = mod
    import study3 as h; h = importlib.reload(h)
    rows = json.load(open(f"{study}_rows.json")); ok = [q for q in rows if q["format_ok"]]
    exp = []
    for q in ok:
        if not q["error"]: continue
        names = list(h.PROB[q["pid"]]["syms"]); fa = h.lam(h.parse(q["answer"], h.PROB[q["pid"]]["syms"]), names); fr = h.lam(h.PROB[q["pid"]]["ref"], names)
        rng = random.Random(99); pts = [h.sample(q["pid"], rng, 3) for _ in range(2000)]
        bad = sum(1 for v in pts if fr(v) not in (None, 0) and h.rel(fa(v), fr(v)) > h.TOL)
        p = bad / len(pts)
        exp.append(dict(run=q["run"], pid=q["pid"], exposed_fraction=p,
                        points_for_99pct=(math.ceil(math.log(0.01) / math.log(1 - p)) if 0 < p < 1 else (1 if p == 1 else None))))
    # majority vote: flag an answer if it disagrees with the plurality answer class on its problem
    maj = dict(caught=0, wrong=0, false_alarms=0, right=0)
    for pid in {q["pid"] for q in ok}:
        grp = [q for q in ok if q["pid"] == pid]
        names = list(h.PROB[pid]["syms"]); rng = random.Random(21); pts = [h.sample(pid, rng, 3) for _ in range(50)]
        fs = {q["run"]: h.lam(h.parse(q["answer"], h.PROB[pid]["syms"]), names) for q in grp}
        classes = []
        for q in grp:
            for c in classes:
                if h.agree_on(fs[q["run"]], fs[c[0]["run"]], pts): c.append(q); break
            else: classes.append([q])
        top = max(len(c) for c in classes); plural = [c for c in classes if len(c) == top]
        for c in classes:
            flagged = not (len(plural) == 1 and c is plural[0])
            for q in c:
                if q["error"]: maj["wrong"] += 1; maj["caught"] += flagged
                else: maj["right"] += 1; maj["false_alarms"] += flagged
    out[study] = dict(exposure=exp, majority_vote=maj)
json.dump(out, open("followups_results.json", "w"), indent=1)
print(json.dumps(out, indent=1))
