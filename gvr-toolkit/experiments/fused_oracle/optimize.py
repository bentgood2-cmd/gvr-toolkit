"""Post-hoc (exploratory, labelled as such): the cheapest check portfolio and order.
For each dataset: every subset of its checks is scored for detection (wrong answers caught),
false alarms (right answers flagged) and cost; for the best subsets, every ordering is scored by
expected cost with early exit (a wrong answer stops at its first failing check; a right answer
pays for every check). Costs are measured wall-clock seconds per answer from study 3, plus a
timed rich-model simulation for the data check. Writes optimize_results.json."""
import itertools, json, math, statistics, time
from study2 import proj_rich, kdrag   # noqa: E402  (re-runs study 2 quickly; only for timing)

def load():
    D = {}
    r1 = json.load(open("study_rows.json"))
    D["study 1: random edits"] = dict(rows=[dict(error=True, units=q["units"], examples=q["examples"], random=q["reference"],
                                                  self=q["self"], **({"data": q["data"]} if q["has_sim"] else {})) for q in r1],
                                       checks=["units", "examples", "random", "self", "data"])
    s2 = json.load(open("study2_results.json"))
    D["study 2 S1: approximations"] = dict(rows=[dict(error=q["error"], units=q["units"], examples=q["examples"], typical=q["typical"],
                                                       random=q["full"]) for q in s2["S1"]], checks=["units", "examples", "typical", "random"])
    D["study 2 S2: hidden assumptions"] = dict(rows=[dict(error=q["error"], examples=q["examples"], typical=q["typical"], random=q["full"],
                                                           symbolic=q["sym_pos"], symbolic_real=q["sym_real"]) for q in s2["S2"]],
                                                checks=["examples", "typical", "random", "symbolic", "symbolic_real"])
    D["study 2 S3: idealised models"] = dict(rows=[dict(error=bool(q["error"]), units=q["units"], examples=q["examples"], typical=q["ideal_sim"],
                                                         data=bool(q["rich_data"])) for q in s2["S3"]], checks=["units", "examples", "typical", "data"])
    s3 = [q for q in json.load(open("study3_rows.json")) if q["format_ok"]]
    D["study 3: model answers"] = dict(rows=[dict(error=q["error"], units=q["units"], limits=q["limits"], consensus=q["consensus"],
                                                   examples=q["examples"], typical=q["typical"], random=q["full"], symbolic=q["symbolic"])
                                              for q in s3], checks=["units", "limits", "consensus", "examples", "typical", "random", "symbolic"])
    import os
    if os.path.exists("study4_rows.json"):
        s4 = [q for q in json.load(open("study4_rows.json")) if q["format_ok"]]
        D["study 4: model answers, non-standard"] = dict(rows=[dict(error=q["error"], units=q["units"], limits=q["limits"], consensus=q["consensus"],
                                                   examples=q["examples"], typical=q["typical"], random=q["full"], symbolic=q["symbolic"])
                                              for q in s4], checks=["units", "limits", "consensus", "examples", "typical", "random", "symbolic"])
    return D, s3

def costs(s3):
    c = {k: statistics.mean(q["cost"][k2] for q in s3) for k, k2 in
         [("units", "units"), ("examples", "examples"), ("typical", "typical"), ("random", "full"), ("symbolic", "symbolic")]}
    c["limits"] = statistics.mean(q["cost"]["limits"] for q in s3 if q["limits"] is not None)
    c["symbolic_real"] = c["symbolic"]
    c["consensus"] = c["random"] / 4 * 3          # 50 points against each of three other runs, vs 200 points
    c["self"] = c["examples"]                     # re-evaluating the claim's own internal relation at two points
    t = time.perf_counter()
    for _ in range(20): proj_rich(20.0, 0.7, kdrag(0.145, 0.074, 0.35))
    c["data"] = (time.perf_counter() - t) / 20    # compute only: real measured data costs far more
    return c

def flags(q, c):  # True if check c flags answer q; None if c not applicable
    v = q.get(c)
    return None if v is None else (not v)

def score(rows, subset, C):
    W = [q for q in rows if q["error"]]; Rt = [q for q in rows if not q["error"]]
    caught = sum(any(flags(q, c) for c in subset) for q in W)
    fa = sum(any(flags(q, c) for c in subset) for q in Rt)
    return dict(detect=caught / len(W) if W else None, caught=caught, wrong=len(W),
                false_alarms=fa, right=len(Rt), cost_right=sum(C[c] for c in subset))

def best_order(rows, subset, C):
    W = [q for q in rows if q["error"]]
    best = None
    for order in itertools.permutations(subset):
        tot = 0.0
        for q in W:
            for c in order:
                tot += C[c]
                if flags(q, c): break
        e = tot / len(W)
        if best is None or e < best[1]: best = (order, e)
    return best

REF_FREE = {"units", "limits", "consensus", "data", "self"}
def cross_class(D, C):
    return {f"false-alarm cap {cap:.0%}": cross_class_cap(D, C, cap) for cap in (0.0, 0.05, 0.15, 1.0)}

def cross_class_cap(D, C, fa_cap):
    """One portfolio for every error class at once (you do not know in advance which class you face).
    Score = mean detection over classes, equal weight; constraint: false-alarm rate <= fa_cap in every class
    that has right answers; tie-break on cost for a right answer (every check runs)."""
    vocab = sorted({c for d in D.values() for c in d["checks"]})
    res = {}
    for label, allowed in (("any check", set(vocab)), ("reference-free only", REF_FREE)):
        cands = [c for c in vocab if c in allowed]; best = None; table = []
        for k in range(1, len(cands) + 1):
            for sub in itertools.combinations(cands, k):
                per = {}
                ok = True
                for name, d in D.items():
                    sc = score(d["rows"], [c for c in sub if c in d["checks"]], C)
                    per[name] = sc
                    if sc["right"] and sc["false_alarms"] / sc["right"] > fa_cap: ok = False
                if not ok: continue
                dets = [v["detect"] for v in per.values() if v["detect"] is not None]
                mdet = statistics.mean(dets) if dets else 0
                cost = sum(C[c] for c in sub)
                key = (-round(mdet, 9), cost)
                if best is None or key < best[0]: best = (key, sub, per)
        if best is None: res[label] = None; continue
        sub, per = best[1], best[2]
        pooled = [q for d in D.values() for q in d["rows"] if q["error"]]
        order, ecost = best_order(pooled, [c for c in sub], C)
        res[label] = dict(portfolio=list(sub), mean_detect=-best[0][0], cost_right_s=best[0][1], best_order=list(order),
                          expected_cost_wrong_s=ecost,
                          per_class={n: dict(detect=v["detect"], false_alarms=f"{v['false_alarms']}/{v['right']}") for n, v in per.items()})
    allcost = sum(C[c] for c in vocab)
    res["all checks"] = dict(cost_right_s=allcost)
    return res

def main():
    D, s3 = load(); C = costs(s3)
    out = dict(costs_s=C, datasets={})
    for name, d in D.items():
        rows, checks = d["rows"], [c for c in d["checks"] if any(q.get(c) is not None for q in d["rows"])]
        if not any(q["error"] for q in rows):   # no wrong answers: only false alarms are informative
            out["datasets"][name] = dict(checks=checks, wrong=0, false_alarms={c: score(rows, [c], C)["false_alarms"] for c in checks}, right=len(rows))
            continue
        allsc = score(rows, checks, C)
        subsets = []
        for k in range(1, len(checks) + 1):
            for s in itertools.combinations(checks, k):
                sc = score(rows, s, C); sc["subset"] = list(s); subsets.append(sc)
        maxdet = max(s["detect"] for s in subsets)
        # cheapest subset reaching the maximum detection, ties broken by fewer false alarms
        top = min((s for s in subsets if s["detect"] == maxdet), key=lambda s: (s["false_alarms"], s["cost_right"]))
        top0 = min((s for s in subsets if s["detect"] == maxdet and s["false_alarms"] == 0), key=lambda s: s["cost_right"], default=None)
        order, ecost = best_order(rows, top["subset"], C)
        _, ecost_all = best_order(rows, checks, C) if len(checks) <= 7 else (None, None)
        single = {c: score(rows, [c], C)["detect"] for c in checks}
        # Pareto frontier on (cost on a right answer, detection, false alarms)
        pareto = [s for s in subsets if not any((o["cost_right"] <= s["cost_right"] and o["detect"] >= s["detect"] and o["false_alarms"] <= s["false_alarms"])
                                                and (o["cost_right"], -o["detect"], o["false_alarms"]) != (s["cost_right"], -s["detect"], s["false_alarms"]) for o in subsets)]
        out["datasets"][name] = dict(checks=checks, single=single, all_checks=allsc, max_detect=maxdet, minimal=top,
                                     minimal_no_false_alarms=top0, best_order=list(order), expected_cost_wrong=ecost,
                                     expected_cost_wrong_all_checks=ecost_all,
                                     pareto=sorted(pareto, key=lambda s: s["cost_right"]))
    out["cross_class"] = cross_class(D, C)
    json.dump(out, open("optimize_results.json", "w"), indent=1)
    print(json.dumps({k: ({kk: v[kk] for kk in ["single", "max_detect", "minimal", "minimal_no_false_alarms", "best_order"]} | {"all": v["all_checks"]}) if "single" in v else v
                      for k, v in out["datasets"].items()}, indent=1))
    print(json.dumps(out["cross_class"], indent=1))
    print("costs (s):", {k: f"{v:.2e}" for k, v in C.items()})

if __name__ == "__main__":
    main()
