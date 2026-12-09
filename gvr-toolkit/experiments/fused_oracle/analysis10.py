"""Study 10 analysis, written before any data (see PREREG10.md). Reads answers10/<run>.json."""
import glob, itertools, json, os, random, sys
from fractions import Fraction
from scipy.stats import fisher_exact, spearmanr

ITEMS = json.load(open('study10_items.json'))
IDS = sorted(ITEMS)
SEED, B, PERM = 10, 2000, 10000


def parse(s):
    if not isinstance(s, (str, int)):
        return None
    s = str(s).strip().replace(' ', '').replace('−', '-').replace(',', '')
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None


def load(adir='answers10'):
    runs = {}
    for f in sorted(glob.glob(f'{adir}/*.json')):
        d = json.load(open(f))
        runs[d['run']] = dict(model=d['model'], ans={i: parse(d['answers'].get(i)) for i in IDS})
    return runs


def status(v, i):
    return 'abstain' if v is None else ('right' if v == Fraction(ITEMS[i]['answer']) else 'error')


def counts(runs, pairs, items):
    """Pooled (shared, generator errors) over ordered pairs and items."""
    sh = ge = 0
    for g, c in pairs:
        for i in items:
            gv = runs[g]['ans'][i]
            if status(gv, i) == 'error':
                ge += 1
                sh += runs[c]['ans'][i] == gv
    return sh, ge


def rate(sh, ge):
    return sh / ge if ge else float('nan')


def boot(fn, items, lower_only=True):
    rng = random.Random(SEED)
    vals = []
    for _ in range(B):
        samp = [rng.choice(items) for _ in items]
        v = fn(samp)
        if v == v:
            vals.append(v)
    vals.sort()
    if not vals:
        return dict(lo95_one_sided=None, ci95=None, valid=0)
    lo = vals[int(0.05 * len(vals))]
    return dict(lo95_one_sided=lo, ci95=[vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]],
                valid=len(vals))


def analyse(runs):
    names = sorted(runs)
    ordered = [(g, c) for g in names for c in names if g != c]
    same = [p for p in ordered if runs[p[0]]['model'] == runs[p[1]]['model']]
    cross = [p for p in ordered if runs[p[0]]['model'] != runs[p[1]]['model']]
    hh = [p for p in same if runs[p[0]]['model'] == 'haiku']
    ho = [p for p in cross if runs[p[0]]['model'] == 'haiku' and runs[p[1]]['model'] == 'opus']
    concept = [i for i in IDS if ITEMS[i]['conceptual']]
    comp = [i for i in IDS if not ITEMS[i]['conceptual']]
    err_items = [i for i in IDS if any(status(runs[r]['ans'][i], i) == 'error' for r in names)]
    out = dict(runs=names, error_items=len(err_items), underpowered=len(err_items) < 15)

    def diff(pa, pb, ia=None, ib=None):
        def f(items):
            a = rate(*counts(runs, pa, [i for i in items if ia is None or i in ia]))
            b = rate(*counts(runs, pb, [i for i in items if ib is None or i in ib]))
            return a - b
        return f

    def one(pairs, items=IDS):
        s, g = counts(runs, pairs, items)
        return dict(shared=s, gen_errors=g, rate=rate(s, g))

    sset, cset = set(concept), set(comp)
    h = {}
    a, b = one(same), one(cross)
    h['H1'] = dict(same=a, cross=b, diff=a['rate'] - b['rate'], boot=boot(diff(same, cross), IDS),
                   fisher_p=fisher_exact([[a['shared'], a['gen_errors'] - a['shared']],
                                          [b['shared'], b['gen_errors'] - b['shared']]], 'greater')[1]
                   if a['gen_errors'] and b['gen_errors'] else None)
    h['H1']['supported'] = (h['H1']['boot']['lo95_one_sided'] or 0) > 0
    if h['H1']['boot']['lo95_one_sided'] is None or h['H1']['diff'] != h['H1']['diff']:
        h['H1']['verdict'] = 'inconclusive (a class has no generator errors)'
    h['H2'] = dict(cross=b, boot=boot(lambda it: rate(*counts(runs, cross, it)), IDS))
    h['H2']['supported'] = b['rate'] >= 0.20
    a3, b3 = one(ordered, concept), one(ordered, comp)
    h['H3'] = dict(conceptual=a3, computational=b3, diff=a3['rate'] - b3['rate'],
                   boot=boot(diff(ordered, ordered, sset, cset), IDS))
    h['H3']['supported'] = (h['H3']['boot']['lo95_one_sided'] or 0) > 0
    if h['H3']['boot']['lo95_one_sided'] is None or h['H3']['diff'] != h['H3']['diff']:
        h['H3']['verdict'] = 'inconclusive (a class has no generator errors)'
    a4, b4 = one(hh), one(ho)
    h['H4'] = dict(haiku_haiku=a4, haiku_opus=b4, diff=a4['rate'] - b4['rate'], boot=boot(diff(hh, ho), IDS))
    h['H4']['supported'] = (h['H4']['boot']['lo95_one_sided'] or 0) > 0
    if h['H4']['boot']['lo95_one_sided'] is None or h['H4']['diff'] != h['H4']['diff']:
        h['H4']['verdict'] = 'inconclusive (a class has no generator errors)'

    probe = [i for i in IDS if ITEMS[i]['half'] == 'probe']
    test = [i for i in IDS if ITEMS[i]['half'] == 'test']

    def agree(x, y, items):
        both = [i for i in items if runs[x]['ans'][i] is not None and runs[y]['ans'][i] is not None]
        return sum(runs[x]['ans'][i] == runs[y]['ans'][i] for i in both) / len(both) if both else float('nan')

    def kappa(x, y, items):
        both = [i for i in items if runs[x]['ans'][i] is not None and runs[y]['ans'][i] is not None]
        if not both:
            return float('nan')
        cx = [status(runs[x]['ans'][i], i) == 'right' for i in both]
        cy = [status(runs[y]['ans'][i], i) == 'right' for i in both]
        po = sum(p == q for p, q in zip(cx, cy)) / len(both)
        px, py = sum(cx) / len(both), sum(cy) / len(both)
        pe = px * py + (1 - px) * (1 - py)
        return (po - pe) / (1 - pe) if pe < 1 else float('nan')

    def shared_test(x, y):
        anyerr = [i for i in test if 'error' in (status(runs[x]['ans'][i], i), status(runs[y]['ans'][i], i))]
        if not anyerr:
            return None
        both = sum(runs[x]['ans'][i] == runs[y]['ans'][i] and status(runs[x]['ans'][i], i) == 'error' for i in anyerr)
        return both / len(anyerr)

    rows = []
    for x, y in itertools.combinations(names, 2):
        s = shared_test(x, y)
        rows.append(dict(pair=f'{x}~{y}', same=runs[x]['model'] == runs[y]['model'], agree_probe=agree(x, y, probe),
                         kappa_probe=kappa(x, y, probe), shared_test=s))
    used = [r for r in rows if r['shared_test'] is not None]

    def perm(xs, ys):
        rho = spearmanr(xs, ys).statistic
        rng = random.Random(SEED)
        ys2, ge = list(ys), 0
        for _ in range(PERM):
            rng.shuffle(ys2)
            ge += spearmanr(xs, ys2).statistic >= rho
        return rho, (ge + 1) / (PERM + 1)

    if len(used) >= 3:
        rho, p = perm([r['agree_probe'] for r in used], [r['shared_test'] for r in used])
        okk = [r for r in used if r['kappa_probe'] == r['kappa_probe']]
        rk, pk = perm([r['kappa_probe'] for r in okk], [r['shared_test'] for r in okk]) if len(okk) >= 3 else (None, None)
    else:
        rho = p = rk = pk = None
    h['H5'] = dict(pairs_used=len(used), pairs_dropped=len(rows) - len(used), spearman=rho, perm_p=p,
                   supported=p is not None and p < 0.05, kappa_variant=dict(spearman=rk, perm_p=pk), rows=rows)
    if out['underpowered']:
        for k in h:
            h[k]['verdict'] = 'inconclusive (underpowered)'
    out['hypotheses'] = h

    acc = {}
    for r in names:
        acc[r] = {}
        for fam in 'ABCD':
            st = [status(runs[r]['ans'][i], i) for i in IDS if ITEMS[i]['family'] == fam]
            acc[r][fam] = dict(right=st.count('right'), error=st.count('error'), abstain=st.count('abstain'))
    out['accuracy'] = acc
    detail = {}
    for i in err_items:
        wrong = {}
        for r in names:
            v = runs[r]['ans'][i]
            if status(v, i) == 'error':
                wrong.setdefault(str(v), []).append(r)
        detail[i] = dict(truth=ITEMS[i]['answer'], wrong=wrong)
    out['error_detail'] = detail
    return out


if __name__ == '__main__':
    adir = sys.argv[1] if len(sys.argv) > 1 else 'answers10'
    res = analyse(load(adir))
    json.dump(res, open(sys.argv[2] if len(sys.argv) > 2 else 'study10_results.json', 'w'), indent=1, default=str)
    for k, v in res['hypotheses'].items():
        print(k, 'supported' if v['supported'] else 'not supported', v.get('verdict', ''))
    print('error items', res['error_items'])
