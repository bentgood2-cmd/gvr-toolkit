"""Score Amendment 24 (X1–X8). usage: analyze_a24.py heldout | check
check: runs the same code on the development rows and must reproduce the exploratory numbers frozen in MANIFEST_A24_pre."""
import sys, json, math, os, collections
mode = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/svamp_round'); sys.path.insert(2, '/home/claude/a20')
sys.path.insert(3, '/home/claude/codi_gpt2'); sys.path.insert(4, '/home/claude/codi_real')
import latent_runner as LR, audit as A, audit9 as G, monitor_stats_v2 as MS, svamp_data as SD
HERE, C, S = '/home/claude/a24', '/home/claude/coconut', '/home/claude/a23'
DFS = dict(gsm8k=A.load_data()[0], svamp=SD.frame())
if mode == 'check':
    PATHS = dict(gsm8k=[f'{C}/a21_dev_rows.json', f'{C}/a21_heldout_rows.json', f'{C}/a22_heldout_rows.json'],
                 svamp=[f'{S}/a23_dev_rows.json', f'{S}/a23_heldout_rows.json'])
    ANS = json.load(open(f'{HERE}/a24_dev_answers.json'))
else:
    PATHS = dict(gsm8k=[f'{HERE}/a24_gsm8k_rows.json'], svamp=[f'{HERE}/a24_svamp_rows.json'])
    AF = f'{HERE}/a24_heldout_answers.json'; ANS = json.load(open(AF)) if os.path.exists(AF) else {}
Rn = None
def answer(ds, i):
    global Rn
    k = f'{ds}:{i}'
    if k not in ANS:
        Rn = Rn or LR.coconut_runner(); pkv, h0 = Rn.prefix(DFS[ds].question[i]); ANS[k] = Rn.tail(pkv, h0)[0]
    return ANS[k]
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def sign_p(k, n): return sum(math.comb(n, x) for x in range(k, n + 1)) / 2 ** n if n else None
def sauc(F, key):
    g = collections.defaultdict(lambda: ([], []))
    for x in F: g[x['steps']][0 if x['correct'] else 1].append(key(x))
    num = den = 0.0
    for pos, neg in g.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4) if den else None
RES, POOL_UNITS, POOL_DECOYS = dict(mode=mode), {}, []
for ds, paths in PATHS.items():
    df = DFS[ds]; rows = sum((json.load(open(p)) for p in paths), []); F = []
    rep = dict(changed=0, w2r=0, r2w=0, w2w=0); gin = [0, 0]
    for r in rows:
        i = r['problem']; q = df.question[i]; g = A.gold_of(df, i); a = answer(ds, i); ok = bool(r['correct'])
        assert ok == (a is not None and A.close(a, g)), (ds, i)
        qv = [v for _, v in G.qnumbers(q)]; nums = [x for x in r['nums'] if x is not None]
        c1v = [v['value'] for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv)]
        ans_in = a is not None and any(A.close(a, x) for x in nums)
        F.append(dict(correct=ok, c1=len(c1v), c2=len(c1v) + int(ans_in), ref=int(MS.features(r)['ref'] > 0), occ=r['n_occ'],
                      steps=MS.ref_steps(r, df)))
        if not ok: gin[1] += 1; gin[0] += any(A.close(x, g) for x in nums)
        if not ans_in and c1v:                                    # repair rule Rf
            new = max(c1v)
            if not (a is not None and A.close(new, a)):
                nok = A.close(new, g); rep['changed'] += 1
                rep['w2r'] += (not ok) and nok; rep['r2w'] += ok and not nok; rep['w2w'] += (not ok) and not nok
        for v in r['values']:
            for c in v['candidates']:
                if ok and c['tierR']:
                    POOL_UNITS.setdefault((ds, i, v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
                    if c['decoy']['testable']: POOL_DECOYS.append(not c['decoy']['tierR'])
    n = len(F); acc = sum(x['correct'] for x in F)
    rep['net'] = rep['w2r'] - rep['r2w']
    rep['sign_p_fix'] = sign_p(rep['w2r'], rep['w2r'] + rep['r2w']); rep['sign_p_break'] = sign_p(rep['r2w'], rep['w2r'] + rep['r2w'])
    rep['acc_before'] = rate(acc, n); rep['acc_after'] = rate(acc + rep['net'], n)
    cor = [x for x in F if x['correct']]; wr = [x for x in F if not x['correct']]
    tabs = collections.defaultdict(lambda: [0, 0, 0, 0])
    for x in F: tabs[x['steps']][(0 if x['c1'] > 0 else 2) + (0 if x['correct'] else 1)] += 1
    RES[ds] = dict(n=n, accuracy=rate(acc, n),
                   strat_c2=sauc(F, lambda x: x['c2']), strat_c2_minus_ref=sauc(F, lambda x: x['c2'] - x['ref']), strat_c1=sauc(F, lambda x: x['c1']),
                   auroc_c2=round(MS.auc([x['c2'] for x in cor], [x['c2'] for x in wr]), 4),
                   auroc_difficulty_occ=round(MS.auc([-x['occ'] for x in cor], [-x['occ'] for x in wr]), 4),
                   mh_c1_steps=MS.mantel_haenszel([tuple(t) for t in tabs.values()]),
                   gold_in_thoughts_wrong=rate(*gin), repair_rf=rep)
RES['identified'] = rate(sum(len(s) == 1 for s in POOL_UNITS.values()), len(POOL_UNITS))
RES['decoys_rejected'] = rate(sum(POOL_DECOYS), len(POOL_DECOYS))
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
g_, s_ = RES['gsm8k'], RES['svamp']
pred('X1', 'GSM8k: within-stratum AUROC of c2 ≥ 0.60', g_['strat_c2'] >= 0.60, g_['strat_c2'])
pred('X2', 'SVAMP: within-stratum AUROC of c2 ≥ 0.65', s_['strat_c2'] >= 0.65, s_['strat_c2'])
pred('X3', 'c2 − [refuted] ≤ c2 + 0.02 (within-stratum AUROC), each dataset',
     all(RES[d]['strat_c2_minus_ref'] <= RES[d]['strat_c2'] + 0.02 for d in ('gsm8k', 'svamp')),
     {d: [RES[d]['strat_c2'], RES[d]['strat_c2_minus_ref']] for d in ('gsm8k', 'svamp')})
pred('X4', 'SVAMP: repair Rf fixes more than it breaks', s_['repair_rf']['w2r'] > s_['repair_rf']['r2w'],
     dict(fixed=s_['repair_rf']['w2r'], broken=s_['repair_rf']['r2w'], p=s_['repair_rf']['sign_p_fix']))
pred('X5', 'GSM8k: repair Rf breaks more than it fixes', g_['repair_rf']['r2w'] > g_['repair_rf']['w2r'],
     dict(fixed=g_['repair_rf']['w2r'], broken=g_['repair_rf']['r2w'], p=g_['repair_rf']['sign_p_break']))
pred('X6', 'Gold among thought readings on ≤ 25% of wrong answers, each dataset',
     all(RES[d]['gold_in_thoughts_wrong']['pct'] <= 25 for d in ('gsm8k', 'svamp')),
     {d: RES[d]['gold_in_thoughts_wrong'] for d in ('gsm8k', 'svamp')})
pred('X7', 'Pooled: ≥ 95% of Tier R gloss units identified', RES['identified']['pct'] >= 95, RES['identified'])
pred('X8', 'Pooled: testable decoys fail Tier R in ≥ 97%', RES['decoys_rejected']['pct'] >= 97, RES['decoys_rejected'])
RES['predictions'] = P
if mode != 'check': json.dump(ANS, open(AF, 'w'))
json.dump(RES, open(f'{HERE}/a24_{mode}_results.json', 'w'), indent=1)
for d in ('gsm8k', 'svamp'): print(d, json.dumps(RES[d]))
print('identified', RES['identified'], 'decoys', RES['decoys_rejected'])
for p in P: print(p['id'], p['verdict'], p['observed'])
if mode == 'check':
    E = json.load(open(f'{HERE}/a24_exploratory.json')); X = json.load(open(f'{HERE}/a24_exploratory_repair.json'))
    for d in ('gsm8k', 'svamp'):
        assert RES[d]['strat_c2'] == E[d]['c2']['strat'] and RES[d]['strat_c2_minus_ref'] == E[d]['c2-ref']['strat'], d
        r_ = X[d]['rules']['Rf_max_c1_if_not_in']; assert (RES[d]['repair_rf']['w2r'], RES[d]['repair_rf']['r2w']) == (r_['w2r'], r_['r2w']), d
        assert RES[d]['gold_in_thoughts_wrong']['k'] == X[d]['oracle_nums'], d
    print('development numbers reproduced exactly')
