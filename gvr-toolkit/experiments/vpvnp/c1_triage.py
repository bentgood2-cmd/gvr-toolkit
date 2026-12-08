"""C1 follow-up (robustness check, added after the main run and labelled as such):
are the k=2 survivors that P0 misses real verifier gaps or equivalent programs?
Re-check every k=2 survivor against a 25x stronger reference verifier (5000 inputs)."""
import json
from statsmodels.stats.proportion import proportion_confint
from gvr import ReferenceVerifier
from corpus import CORPUS, sites, apply, homs, make_run

out, tot = {}, {"masked": 0, "masked_equiv": 0, "predicted": 0, "predicted_equiv": 0}
for name, (src, ref, samp) in CORPUS.items():
    run = make_run()
    weak = ReferenceVerifier(lambda i, ref=ref: ref(*i), run, samp, n=200)
    strong = ReferenceVerifier(lambda i, ref=ref: ref(*i), run, samp, n=5000)
    S = sites(src); fom = [weak.check(apply(src, [s])).ok for s in S]
    rows = []
    for c in homs(S, 2):
        m = apply(src, [S[j] for j in c])
        if weak.check(m).ok:
            kind = "predicted" if all(fom[j] for j in c) else "masked"
            eq = strong.check(m).ok
            tot[kind] += 1; tot[kind + "_equiv"] += eq
            rows.append({"kind": kind, "survives_5000": eq, "src": m})
    out[name] = rows
n, x = tot["masked"] + tot["predicted"], tot["predicted"]
lo, hi = proportion_confint(x, n, method="wilson")
tot["pooled_recall"] = x / n; tot["recall_wilson95"] = [lo, hi]
print(json.dumps(tot, indent=1))
for name, rows in out.items():
    for r in rows:
        if r["kind"] == "masked":
            print(f"--- {name} masked HOM (survives 5000 inputs: {r['survives_5000']})\n{r['src']}")
json.dump({"totals": tot, "per_function": out}, open("results/c1_triage.json", "w"), indent=1)
