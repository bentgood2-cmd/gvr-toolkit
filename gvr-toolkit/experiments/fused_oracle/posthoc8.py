"""Study 8, post hoc (not pre-registered): two questions about the reference-free limit checks.

1. Convergence: re-check each failing limit at a second, smaller extreme (eps 1e-12 against 1e-7) and fail it
   only if the deviation has not shrunk by at least half. A wrong leading behaviour keeps a constant
   deviation; a right one that converges slowly (fractional powers, logarithms) shrinks.
2. Full answers: detection using only reduced answers that are not the full answer restated.
Writes posthoc8_results.json.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.environ.get('GVR_PATH', '../..'))
import study7 as S7  # noqa: E402
import study3 as H  # noqa: E402
import study8 as S8  # noqa: E402
from gvr import mechanical_limits  # noqa: E402

EPS1, EPS2, TOL, DRAWS = 1e-7, 1e-12, 1e-3, 5


def deviations(cand, exp_fn, P, idx, lim, c):
    """Same draws as gvr.limits.check_limits for limit index idx; returns list of (d1, d2) or 'undef'."""
    rng = random.Random(0 * 1000 + idx)
    p = {q.name: q for q in P}[lim.param]
    out = []
    for _ in range(100 * DRAWS):
        if len(out) == DRAWS:
            break
        base = {q.name: rng.uniform(*q.typical) for q in P}
        if c is not None and not c(base):
            continue
        ds = []
        for eps in (EPS1, EPS2):
            pt = dict(base)
            pt[lim.param] = (p.typical[0] or 1.0) * eps
            if c is not None and not c(pt):
                ds.append(None)
                continue
            e, a = exp_fn(pt), cand(pt)
            if e is None:
                ds.append(None)
            elif a is None:
                ds.append(math.inf)
            elif e == 0:
                b = cand(base)
                ds.append(math.inf if b is None else float(abs(a) / (TOL * abs(b))) * TOL)
            else:
                ds.append(float(abs(a / e - 1)))
        if ds[0] is None:
            continue
        out.append(tuple(ds))
    return out


def fails(dev, rule):
    for d1, d2 in dev:
        if d1 <= TOL:
            continue
        if rule == 'single':
            return True
        if d1 == math.inf or d2 is None or not (d2 <= TOL or d2 <= 0.5 * d1):  # undefined fails (audit fix)
            return True
    return False


def main():
    probs = {p['key']: p for p in S7.load()}
    D7 = json.load(open('study7_rows.json'))
    D8 = json.load(open('study8_rows.json'))
    full = {(r['model'], r['item']): r['full_answer'] for r in D8['items']}
    out = {}
    for model in S8.MODELS:
        ans = S8.load_checker(model)
        known = {}
        for ik, raw in ans.items():
            key, par = ik.split('|')
            pr = probs[key]
            if str(raw).strip().upper() == 'UNKNOWN':
                continue
            try:
                fn = H.lam(pr['parse'](str(raw), pr['syms']), pr['names'])
            except Exception:
                continue
            known.setdefault(key, {})[f'{par}->0'] = (fn, full[(model, ik)])

        def flagged(key, cand, rule, reduced_only=False):
            pr = probs[key]
            P, c = S8.params(pr), S8.constraint(pr)
            for idx, lim in enumerate(mechanical_limits(P)):
                k = known.get(key, {}).get(lim.label)
                if k is None or (reduced_only and k[1]):
                    continue
                if fails(deviations(cand, k[0], P, idx, lim, c), rule):
                    return True
            return False

        res = {}
        for rule in ('single', 'converging'):
            for reduced_only in (False, True):
                tag = f"{rule}{'_reduced_only' if reduced_only else ''}"
                mut = sum(flagged(r['key'], H.lam(probs[r['key']]['parse'](r['mutant'], probs[r['key']]['syms']),
                                                  probs[r['key']]['names']), rule, reduced_only)
                          for r in D7['mutants'])
                fa = sum(flagged(r['key'], H.lam(probs[r['key']]['parse'](r['answer'], probs[r['key']]['syms']),
                                                 probs[r['key']]['names']), rule, reduced_only)
                         for r in D7['candidates'] if not r['wrong'])
                real = sum(flagged(r['key'], H.lam(probs[r['key']]['parse'](r['answer'], probs[r['key']]['syms']),
                                                   probs[r['key']]['names']), rule, reduced_only)
                           for r in D7['candidates'] if r['wrong'])
                res[tag] = dict(mutants=mut, n_mutants=len(D7['mutants']), false_alarms=fa, n_correct=725,
                                real=real, n_real=7)
                print(model, tag, res[tag], flush=True)
        out[model] = res
    json.dump(out, open('posthoc8_results.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
