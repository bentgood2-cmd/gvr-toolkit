"""Study 8: mechanical limits without a reference (see PREREG8.md, written before any checker answered).

Usage: python study8.py   (reads checkers8/<model>_<study>.json, study7_rows.json, study8_items.json)
Writes study8_rows.json and study8_results.json. Scoring uses gvr.limits exactly as released (0.5.0).
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.environ.get('GVR_PATH', '../..'))
import study7 as S7  # noqa: E402
import study3 as H  # noqa: E402
from gvr import Param, check_limits  # noqa: E402
from scipy.stats import binomtest, fisher_exact  # noqa: E402

MODELS = ('opus', 'haiku')
STUDIES = ('S3', 'S4', 'S6')


def params(pr):
    return [Param(s, pr['syms'][s][2], pr['syms'][s][3], pr['syms'][s][1] == H.DIMLESS) for s in pr['names']]


def constraint(pr):
    if pr['cons'] is None:
        return None
    return lambda p: eval(pr['cons'], {'math': math}, dict(p))


def load_checker(model):
    out = {}
    for st in STUDIES:
        d = json.load(open(f'checkers8/{model}_{st}.json'))
        for k, v in d['answers'].items():
            out[f'{st}:{k}'] = v
    return out


def main():
    items = json.load(open('study8_items.json'))
    probs = {p['key']: p for p in S7.load()}
    D7 = json.load(open('study7_rows.json'))
    ctx = {}
    for key, pr in probs.items():
        ctx[key] = dict(fr=H.lam(pr['ref'], pr['names']), P=params(pr), c=constraint(pr))

    reduced = {}      # model -> key -> {label: (fn or None, status)}
    item_rows = []
    for model in MODELS:
        ans = load_checker(model)
        reduced[model] = {}
        for ik, it in items.items():
            key = f"{it['study']}:{it['pid']}"
            pr, cx = probs[key], ctx[key]
            label = f"{it['param']}->0"
            raw = ans.get(ik)
            status, fn, is_full = 'unknown', None, False
            if raw is None:
                status = 'missing'
            elif str(raw).strip().upper() != 'UNKNOWN':
                try:
                    expr = pr['parse'](str(raw), pr['syms'])
                    fn = H.lam(expr, pr['names'])
                except Exception:
                    status = 'unparseable'
                else:
                    # same limit list (hence same draws) as the flagging below; grading with a one-limit
                    # list drew different points (ledger error 24)
                    ok = check_limits(cx['fr'], {label: fn}, cx['P'], constraint=cx['c'])
                    status = 'correct' if ok.passed else ('wrong' if ok.failed else 'skipped')
                    rng = random.Random(5)
                    pts = []
                    while len(pts) < 20:
                        v = {s: rng.uniform(*pr['syms'][s][2]) for s in pr['names']}
                        if cx['c'] is None or cx['c'](v):
                            pts.append(v)
                    vals = [(fn(v), cx['fr'](v)) for v in pts]
                    is_full = all(a is not None and b not in (None, 0) and abs(a / b - 1) < 1e-6 for a, b in vals)
            if status not in ('correct', 'wrong'):
                fn_use = None
            else:
                fn_use = fn
            reduced[model].setdefault(key, {})[label] = (fn_use, status)
            item_rows.append(dict(model=model, item=ik, answer=raw, status=status, full_answer=is_full))

    def flags(model, key, cand_fn, only_correct=False):
        known = {lab: fn for lab, (fn, st) in reduced[model].get(key, {}).items()
                 if fn is not None and (st == 'correct' or not only_correct)}
        if not known:
            return False
        cx = ctx[key]
        return not check_limits(cand_fn, known, cx['P'], constraint=cx['c']).ok

    cand = {'mutants': [], 'correct': [], 'real': []}
    for r in D7['mutants']:
        pr = probs[r['key']]
        fm = H.lam(pr['parse'](r['mutant'], pr['syms']), pr['names'])
        row = dict(key=r['key'], mutant=r['mutant'], has_stated=r['has_stated'], S1=r['S1'], S2=r['S2'])
        for m in MODELS:
            row[m] = flags(m, r['key'], fm)
            row[m + '_by_correct'] = flags(m, r['key'], fm, only_correct=True)
        cand['mutants'].append(row)
    for r in D7['candidates']:
        pr = probs[r['key']]
        fa = H.lam(pr['parse'](r['answer'], pr['syms']), pr['names'])
        row = dict(key=r['key'], run=r['run'], answer=r['answer'])
        for m in MODELS:
            row[m] = flags(m, r['key'], fa)
        cand['real' if r['wrong'] else 'correct'].append(row)
    json.dump(dict(items=item_rows, **cand), open('study8_rows.json', 'w'), indent=1)
    analyse()


def analyse():
    D = json.load(open('study8_rows.json'))
    rate = S7.rate
    R = {}
    for m in MODELS:
        its = [r for r in D['items'] if r['model'] == m]
        st = {s: sum(r['status'] == s for r in its) for s in ('correct', 'wrong', 'unknown', 'unparseable',
                                                               'missing', 'skipped')}
        answered = st['correct'] + st['wrong']
        R[m] = dict(items=len(its), status=st, accuracy=rate(st['correct'], answered),
                    full_answers=sum(r['full_answer'] for r in its),
                    mutants=rate(sum(r[m] for r in D['mutants']), len(D['mutants'])),
                    mutants_by_correct=rate(sum(r[m + '_by_correct'] for r in D['mutants']), len(D['mutants'])),
                    false_alarms=rate(sum(r[m] for r in D['correct']), len(D['correct'])),
                    false_alarm_list=[dict(key=r['key'], run=r['run']) for r in D['correct'] if r[m]],
                    real=[dict(key=r['key'], run=r['run'], flagged=r[m]) for r in D['real']])
    MS = [r for r in D['mutants'] if r['has_stated']]
    b = sum(r['opus'] and not r['S1'] for r in MS)
    c = sum(r['S1'] and not r['opus'] for r in MS)
    p3 = binomtest(b, b + c, 0.5, alternative='greater').pvalue if b + c else 1.0
    diff = lambda rs: (sum(r['opus'] for r in rs) - sum(r['S1'] for r in rs)) / len(rs)
    o, h = R['opus']['status'], R['haiku']['status']
    p5 = fisher_exact([[h['wrong'], h['correct']], [o['wrong'], o['correct']]], alternative='greater')[1]
    Hy = {
        'H1': dict(**R['opus']['mutants'], thr='>=0.80'),
        'H2': dict(**R['opus']['false_alarms'], thr='<=0.05'),
        'H3': dict(opus_only=b, S1_only=c, p=p3, diff=diff(MS), ci=S7.boot(MS, diff), n=len(MS),
                   opus=sum(r['opus'] for r in MS), S1=sum(r['S1'] for r in MS)),
        'H4': dict(**R['opus']['accuracy'], thr='>=0.90'),
        'H5': dict(haiku_wrong=h['wrong'], haiku_answered=h['wrong'] + h['correct'], opus_wrong=o['wrong'],
                   opus_answered=o['wrong'] + o['correct'], p=p5),
        'H6': dict(**R['haiku']['false_alarms'], thr='>0.05'),
    }
    Hy['H1']['verdict'] = 'supported' if Hy['H1']['rate'] >= 0.80 else 'not supported'
    Hy['H2']['verdict'] = 'supported' if Hy['H2']['rate'] <= 0.05 else 'not supported'
    Hy['H3']['verdict'] = 'supported' if p3 < 0.05 and b > c else 'not supported'
    Hy['H4']['verdict'] = 'supported' if (Hy['H4']['rate'] or 0) >= 0.90 else 'not supported'
    Hy['H5']['verdict'] = 'supported' if p5 < 0.05 else 'not supported'
    Hy['H6']['verdict'] = 'supported' if Hy['H6']['rate'] > 0.05 else 'not supported'
    R['H'] = Hy
    json.dump(R, open('study8_results.json', 'w'), indent=1)
    for m in MODELS:
        print(m, {k: R[m][k] for k in ('status', 'full_answers')},
              'acc', R[m]['accuracy']['rate'], 'mut', R[m]['mutants']['rate'],
              'mut_by_correct', R[m]['mutants_by_correct']['rate'], 'FA', R[m]['false_alarms']['k'],
              'real', sum(x['flagged'] for x in R[m]['real']), '/', len(R[m]['real']))
    for k, v in Hy.items():
        print(k, v['verdict'], {a: b for a, b in v.items() if a not in ('verdict', 'ci')})


if __name__ == '__main__':
    analyse() if 'analyse' in sys.argv else main()
