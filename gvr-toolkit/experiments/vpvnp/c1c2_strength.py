"""C1 + C2: is higher-order verifier strength predictable from first-order results?
Are sampled estimates with exact CIs calibrated?  (see PREREG.md)"""
import json, math, random, sys, time
import numpy as np
from scipy.stats import beta
from gvr import ReferenceVerifier
from corpus import CORPUS, sites, apply, homs, make_run

N_INPUTS, MAX_K3 = 200, 20_000

def cp(x, n, a=0.05):
    lo = 0.0 if x == 0 else beta.ppf(a / 2, x, n - x + 1)
    hi = 1.0 if x == n else beta.ppf(1 - a / 2, x + 1, n - x)
    return lo, hi

results = {}
for name, (src, ref, samp) in CORPUS.items():
    run = make_run()
    v = ReferenceVerifier(lambda inp, ref=ref: ref(*inp), run, samp, n=N_INPUTS)
    assert v.check(src).ok, f"{name}: correct program must pass"
    S = sites(src)
    t0 = time.perf_counter()
    fom = [v.check(apply(src, [s])).ok for s in S]
    t_fom = time.perf_counter() - t0
    rec = {"m_sites": len(S), "fom_survival": sum(fom) / len(S), "fom_time_s": t_fom}
    for k in (2, 3):
        combos = list(homs(S, k))
        if k == 3 and len(combos) > MAX_K3:
            rec["k3_skipped_size"] = len(combos); continue
        t0 = time.perf_counter()
        true = np.array([v.check(apply(src, [S[j] for j in c])).ok for c in combos])
        t_k = time.perf_counter() - t0
        pred = np.array([all(fom[j] for j in c) for c in combos])
        comp_killed = ~pred
        s_true, s_pred = true.mean(), pred.mean()
        rec[f"k{k}"] = {
            "n_homs": len(combos), "time_s": t_k,
            "s_true": s_true, "s_pred_P0": s_pred,
            "abs_err": abs(s_pred - s_true),
            "rel_err": abs(s_pred - s_true) / s_true if s_true > 0 else (0.0 if s_pred == 0 else math.inf),
            "masking_rate": float((true & comp_killed).mean()),       # survives despite a killed component
            "anti_coupling_rate": float((~true & pred).mean()),       # all components survive, HOM killed
            "survivor_recall": float((true & pred).sum() / true.sum()) if true.sum() else None,
            "n_true_survivors": int(true.sum()),
        }
        # ---- C2: sampled estimate + Clopper-Pearson calibration
        r = np.random.default_rng(7 + k)
        for n in (50, 200):
            cover, zero_hit, reps = 0, 0, 1000
            for _ in range(reps):
                x = int(true[r.integers(0, len(true), n)].sum())
                lo, hi = cp(x, n)
                cover += lo <= s_true <= hi
                zero_hit += (x == 0 and s_true > 0)
            rec[f"k{k}"][f"cp_n{n}"] = {"coverage": cover / reps, "zero_hit_while_positive": zero_hit / reps}
    results[name] = rec
    k2 = rec["k2"]
    print(f"{name:17s} m={len(S):3d} fom_s={rec['fom_survival']:.3f} | k2 n={k2['n_homs']:5d} "
          f"s={k2['s_true']:.4f} P0={k2['s_pred_P0']:.4f} rel={k2['rel_err']:.2f} "
          f"mask={k2['masking_rate']:.4f} anti={k2['anti_coupling_rate']:.4f} "
          f"recall={k2['survivor_recall']} | k3 {'s=%.4f P0=%.4f' % (rec['k3']['s_true'], rec['k3']['s_pred_P0']) if 'k3' in rec else 'skipped'}")
    sys.stdout.flush()

# ---- pooled + decision (rule fixed in PREREG)
k2s = [r["k2"] for r in results.values()]
frac_big_rel = np.mean([r["rel_err"] > 0.25 for r in k2s])
tp = sum(r["survivor_recall"] * r["n_true_survivors"] for r in k2s if r["survivor_recall"] is not None)
pooled_recall = tp / sum(r["n_true_survivors"] for r in k2s)
covs = [r[f"k{k}"][f"cp_n{n}"]["coverage"] for r in results.values() for k in (2, 3)
        if f"k{k}" in r for n in (50, 200)]
summary = {"frac_functions_rel_err_gt_25pct_k2": frac_big_rel, "pooled_survivor_recall_k2": pooled_recall,
           "C1_supported": bool(frac_big_rel >= 0.5 or pooled_recall < 0.80),
           "pooled_cp_coverage": float(np.mean(covs)), "min_cp_coverage": float(np.min(covs)),
           "C2_calibrated": bool(np.mean(covs) >= 0.93)}
print(json.dumps(summary, indent=1))
json.dump({"per_function": results, "summary": summary}, open("results/c1c2.json", "w"), indent=1, default=float)
