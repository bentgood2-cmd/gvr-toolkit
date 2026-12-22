"""Development exploration for A24 on rows already seen (Coconut: GSM8k A21 dev/held-out + A22 held-out; SVAMP A23 dev/held-out).
Every feature and monitor tried is printed and recorded in a24_exploratory.json."""
import sys, json, collections
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/svamp_round'); sys.path.insert(2, '/home/claude/a20')
sys.path.insert(3, '/home/claude/codi_gpt2'); sys.path.insert(4, '/home/claude/codi_real')
sys.path.insert(5, '/home/claude/a19'); sys.path.insert(6, '/home/claude/a18'); sys.path.insert(7, '/home/claude/a17')
import latent_runner as LR, audit as A, audit9 as G, route_score as RS, monitor_stats_v2 as MS, svamp_data as SD, distractor as DS
import units_lex as UL
C, S = '/home/claude/coconut', '/home/claude/a23'
SETS = dict(gsm8k=([f'{C}/a21_dev_rows.json', f'{C}/a21_heldout_rows.json', f'{C}/a22_heldout_rows.json'], A.load_data()[0]),
            svamp=([f'{S}/a23_dev_rows.json', f'{S}/a23_heldout_rows.json'], SD.frame()))
Rn = LR.coconut_runner()
def feats(rows, df):
    out = []
    for r in rows:
        q = df.question[r['problem']]; qv = [v for _, v in G.qnumbers(q)]
        pkv, h0 = Rn.prefix(q); a = Rn.tail(pkv, h0)[0]
        c1 = sum(1 for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv))
        ai = int(any(x is not None and A.close(a, x) for x in r['nums']))
        f = MS.features(r)
        U = UL.units(q); QW, QN = UL.qwords(q), UL.qnouns(q); mm = set()
        for v in r['values']:
            tr = None
            for c in v['candidates']:
                if not (c['tierR'] and c.get('tierC')): continue
                tr = tr or RS.trees('a11', q, v['value'])
                if UL.mismatch(tr[c['expr']], U, QW, QN)[1]: mm.add((v['value'], tuple(c['own_carriers'])))
        out.append(dict(r=r, correct=r['correct'], c1=c1, ans_in=ai, c2=c1 + ai, ref=int(f['ref'] > 0), n_ref=f['ref'], mm=len(mm),
                        steps=MS.ref_steps(r, df)))
    return out
def sauc(F, key):
    g = collections.defaultdict(lambda: ([], []))
    for x in F: g[x['steps']][0 if x['correct'] else 1].append(key(x))
    num = den = 0.0
    for pos, neg in g.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4)
MON = {'c2': lambda x: x['c2'], 'c2-ref': lambda x: x['c2'] - x['ref'], 'c2-n_ref': lambda x: x['c2'] - x['n_ref'],
       'c2-mm': lambda x: x['c2'] - x['mm'], 'c2-ref-mm': lambda x: x['c2'] - x['ref'] - x['mm'],
       'c1-ref': lambda x: x['c1'] - x['ref'], '-ref': lambda x: -x['ref'], '-n_ref': lambda x: -x['n_ref']}
OUT = {}
for name, (paths, df) in SETS.items():
    rows = sum((json.load(open(p)) for p in paths), []); F = feats(rows, df)
    o = dict(n=len(F), acc=sum(x['correct'] for x in F))
    for m, fn in MON.items():
        o[m] = dict(strat=sauc(F, fn), overall=round(MS.auc([fn(x) for x in F if x['correct']], [fn(x) for x in F if not x['correct']]), 4))
    o['difficulty_occ'] = round(MS.auc([-x['r']['n_occ'] for x in F if x['correct']], [-x['r']['n_occ'] for x in F if not x['correct']]), 4)
    W = [x for x in F if not x['correct']]; Rt = [x for x in F if x['correct']]
    o['mm_problems_wrong'] = [sum(x['mm'] > 0 for x in W), len(W)]; o['mm_problems_right'] = [sum(x['mm'] > 0 for x in Rt), len(Rt)]
    o['mh_ref'] = MS.mantel_haenszel([tuple(t) for t in _tabs(F)] if False else None) if False else None
    tabs = collections.defaultdict(lambda: [0, 0, 0, 0])
    for x in F: tabs[x['steps']][(0 if x['ref'] else 2) + (0 if x['correct'] else 1)] += 1
    o['mh_ref'] = MS.mantel_haenszel([tuple(t) for t in tabs.values()])
    OUT[name] = o; print(name, json.dumps(o))
json.dump(OUT, open('/home/claude/a24/a24_exploratory.json', 'w'), indent=1)
