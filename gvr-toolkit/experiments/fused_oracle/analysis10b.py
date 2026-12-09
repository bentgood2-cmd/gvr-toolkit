"""Study 10b scoring. Runs only after the stage's truth file exists and its hash matches PREREG10B.md.
  python3 analysis10b.py pilot   -> errors per family and level, and the level chosen by the pre-registered rule
  python3 analysis10b.py main    -> H1-H5 with analysis10's code on the main items
"""
import glob, hashlib, json, re, sys
from fractions import Fraction

stage = sys.argv[1]
truth = json.load(open(f'study10b_{stage}_truth.json'))
h = hashlib.sha256(json.dumps(truth, sort_keys=True).encode()).hexdigest()
assert h in open('PREREG10B.md').read(), 'truth hash not pre-registered'
items = json.load(open(f'study10b_{stage}_items.json'))


def parse(s):
    try:
        return Fraction(str(s).strip().replace(' ', '').replace('−', '-').replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return None


if stage == 'pilot':
    out = {}
    for f in sorted(glob.glob('answers10b/pilot-*.json')):
        run = re.search(r'pilot-(\w+)', f).group(1)
        a = json.load(open(f))
        for k, it in items.items():
            v = parse(a.get(k))
            st = 'abstain' if v is None else ('right' if v == Fraction(truth[k]) else 'error')
            cell = out.setdefault(it['family'], {}).setdefault(str(it['level']), {})
            cell[f'{run}_{st}'] = cell.get(f'{run}_{st}', 0) + 1
    chosen = {}
    for fam, lv in out.items():
        ok = [int(l) for l in sorted(lv) if sum(v for k, v in lv[l].items() if k.endswith('_error')) >= 3]
        chosen[fam] = min(ok) if ok else 3
    res = dict(cells=out, chosen_levels=chosen, truth_sha256=h)
    json.dump(res, open('study10b_pilot_results.json', 'w'), indent=1)
    print(json.dumps(res, indent=1))
else:
    import analysis10 as A
    A.ITEMS = {k: dict(v, answer=truth[k]) for k, v in items.items()}
    A.IDS = sorted(A.ITEMS)
    runs = {}
    for f in sorted(glob.glob('answers10b/main-*.json')):
        run = re.search(r'main-([\w-]+)\.json', f).group(1)
        a = json.load(open(f))
        runs[run] = dict(model=run.split('-')[0], ans={i: A.parse(a.get(i)) for i in A.IDS})
    res = A.analyse(runs)
    res['truth_sha256'] = h
    json.dump(res, open('study10b_results.json', 'w'), indent=1, default=str)
    for k, v in res['hypotheses'].items():
        print(k, 'supported' if v['supported'] else 'not supported', v.get('verdict', ''))
    print('error items', res['error_items'])
