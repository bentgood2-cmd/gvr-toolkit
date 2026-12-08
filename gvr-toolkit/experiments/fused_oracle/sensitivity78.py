"""Sensitivity of Studies 7 and 8 to their arbitrary settings (post hoc robustness check).

Varies one setting at a time around the defaults (eps 1e-7, tolerance 1e-3, 5 draws, seed 0):
eps in {1e-5, 1e-9}, tolerance in {1e-2, 1e-4}, draws in {3, 10}, seed offset in {1, 2, 3, 4}.
Study 7: stated limits (S1) and every parameter to zero (S2) with the reference; detection on the 283 planted
errors of problems with stated limits, on all 350, and false alarms on the 725 correct answers.
Study 8: Opus's reduced answers (no reference); detection on 350 and false alarms on 725.
Writes sensitivity78_results.json.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.environ.get('GVR_PATH', '../..'))
import study7 as S7  # noqa: E402
import study3 as H  # noqa: E402
import study8 as S8  # noqa: E402
from gvr import check_limits  # noqa: E402

DEFAULT = dict(eps=1e-7, tol=1e-3, draws=5, seed=0)
VARIANTS = [('default', {})] + [(f'eps={e:g}', dict(eps=e)) for e in (1e-5, 1e-9)] + \
    [(f'tol={t:g}', dict(tol=t)) for t in (1e-2, 1e-4)] + [(f'draws={d}', dict(draws=d)) for d in (3, 10)] + \
    [(f'seed={s}', dict(seed=s)) for s in (1, 2, 3, 4)]

_orig_build = S7.build_limit


def configure(cfg):
    S7.TOL_LIM, S7.DRAWS = cfg['tol'], cfg['draws']

    def extreme_value(pr, par, target, v):
        if target == 0:
            return (pr['syms'][par][2][0] or 1.0) * cfg['eps']
        if target == 'oo':
            return pr['syms'][par][3][1] / cfg['eps']
        if isinstance(target, (int, float)):
            return target * (1 + cfg['eps'])
        return float(H.lam(pr['parse'](target, pr['names']), pr['names'])(v))
    S7.extreme_value = extreme_value
    S7.build_limit = lambda pr, fr, par, target, seed: _orig_build(pr, fr, par, target, seed + 10000 * cfg['seed'])


def study7(cfg, probs, D7):
    configure(cfg)
    caught = {'S1': 0, 'S2': 0, 'S1_all': 0, 'S2_all': 0}
    fa = {'S1': 0, 'S2': 0}
    strat = {}
    for key, pr in probs.items():
        fr = H.lam(pr['ref'], pr['names'])
        strat[key] = S7.strategies(pr, fr)
    for r in D7['mutants']:
        pr = probs[r['key']]
        fm = H.lam(pr['parse'](r['mutant'], pr['syms']), pr['names'])
        S = strat[r['key']]
        c1 = any(not S7.limit_passes(fm, pts) for _, pts in S['S1'])
        c2 = any(not S7.limit_passes(fm, pts) for _, pts in S['S2'])
        caught['S1_all'] += c1
        caught['S2_all'] += c2
        if r['has_stated']:
            caught['S1'] += c1
            caught['S2'] += c2
    for r in D7['candidates']:
        if r['wrong']:
            continue
        pr = probs[r['key']]
        fa_fn = H.lam(pr['parse'](r['answer'], pr['syms']), pr['names'])
        S = strat[r['key']]
        fa['S1'] += any(not S7.limit_passes(fa_fn, pts) for _, pts in S['S1'])
        fa['S2'] += any(not S7.limit_passes(fa_fn, pts) for _, pts in S['S2'])
    return dict(stated_subset=dict(S1=caught['S1'], S2=caught['S2'], n=283),
                all=dict(S1=caught['S1_all'], S2=caught['S2_all'], n=350), false_alarms=dict(**fa, n=725))


def study8(cfg, probs, D7, known):
    kw = dict(eps=cfg['eps'], tol=cfg['tol'], draws=cfg['draws'], seed=cfg['seed'])

    def flag(key, fn):
        k = known.get(key)
        if not k:
            return False
        pr = probs[key]
        return not check_limits(fn, k, S8.params(pr), constraint=S8.constraint(pr), **kw).ok
    mut = sum(flag(r['key'], H.lam(probs[r['key']]['parse'](r['mutant'], probs[r['key']]['syms']),
                                   probs[r['key']]['names'])) for r in D7['mutants'])
    fa = sum(flag(r['key'], H.lam(probs[r['key']]['parse'](r['answer'], probs[r['key']]['syms']),
                                  probs[r['key']]['names'])) for r in D7['candidates'] if not r['wrong'])
    real = sum(flag(r['key'], H.lam(probs[r['key']]['parse'](r['answer'], probs[r['key']]['syms']),
                                    probs[r['key']]['names'])) for r in D7['candidates'] if r['wrong'])
    return dict(mutants=mut, n=350, false_alarms=fa, n_correct=725, real=real, n_real=7)


def main():
    probs = {p['key']: p for p in S7.load()}
    D7 = json.load(open('study7_rows.json'))
    known = {}
    for ik, raw in S8.load_checker('opus').items():
        key, par = ik.split('|')
        pr = probs[key]
        if str(raw).strip().upper() == 'UNKNOWN':
            continue
        known.setdefault(key, {})[f'{par}->0'] = H.lam(pr['parse'](str(raw), pr['syms']), pr['names'])
    out = {}
    for name, ch in VARIANTS:
        cfg = dict(DEFAULT, **ch)
        out[name] = dict(study7=study7(cfg, probs, D7), study8_opus=study8(cfg, probs, D7, known))
        s7, s8 = out[name]['study7'], out[name]['study8_opus']
        print(f"{name:12s} S7 stated {s7['stated_subset']['S1']}/283 zeros {s7['stated_subset']['S2']}/283 "
              f"zeros-all {s7['all']['S2']}/350 FA S1 {s7['false_alarms']['S1']} S2 {s7['false_alarms']['S2']} | "
              f"S8 opus {s8['mutants']}/350 FA {s8['false_alarms']} real {s8['real']}/7", flush=True)
    json.dump(out, open('sensitivity78_results.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
