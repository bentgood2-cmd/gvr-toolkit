"""Score Amendment 30 (CoLaR at thinking speed 5). usage: analyze_a30.py dev|heldout.
Metrics as analyze_a28.py plus the operand-aware concept measure (A29) and comparisons with A28's speed-2 held-out set."""
import sys, json, math, os, collections
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
for p in ('/home/claude/colar', '/home/claude/svamp_round', '/home/claude/a20', '/home/claude/codi_gpt2', '/home/claude/codi_real'): sys.path.append(p)
import audit as A, audit9 as G, monitor_stats_v2 as MS, distractor as DS
HERE = '/home/claude/a30'
rows = json.load(open(f'{HERE}/a30_{split}_rows.json')); df, _ = A.load_data()
AF = f'{HERE}/a30_{split}_answers.json'; ANS = json.load(open(AF)) if os.path.exists(AF) else {}
if any(str(r['problem']) not in ANS for r in rows):
    import colar_runner as CR, torch
    torch.set_num_threads(2); Rn = CR.ColarRunner(speed=5)
    for r in rows:
        if str(r['problem']) not in ANS:
            Rn.n_lat = None; pkv, h0 = Rn.prefix(df.question[r['problem']]); ANS[str(r['problem'])] = Rn.tail(pkv, h0)[0]
    json.dump(ANS, open(AF, 'w'))
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def fisher_greater(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / math.comb(n1 + n2, k)
for r in rows: assert bool(r['correct']) == A.close(ANS[str(r['problem'])], A.gold_of(df, r['problem'])), r['problem']
cor = [r for r in rows if r['correct']]; wr = [r for r in rows if not r['correct']]
R = dict(split=split, n=len(rows), accuracy=rate(len(cor), len(rows)), mean_thoughts=round(sum(r['n_lat'] for r in rows) / len(rows), 2))
tR = [(r, v, c) for r in cor for v in r['values'] for c in v['candidates'] if c['tierR']]; tC = [x for x in tR if x[2]['tierC']]
g = {}
for r, v, c in tR: g.setdefault((r['problem'], v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
R['identified'] = rate(sum(len(s) == 1 for s in g.values()), len(g))
dt = [c['decoy'] for _, _, c in tR if c['decoy']['testable']]; R['decoys_rejected'] = rate(sum(not d['tierR'] for d in dt), len(dt))
R['problems_tierC'] = rate(len({r['problem'] for r, _, _ in tC}), len(cor))
sc = [(r, v, c) for r, v, c in tC if c['concept'] is not None]
def lits(r):
    st = A.parse_program(df.answer[r['problem']]); return DS.ref_literals(st) if st else []
R['concept'] = rate(sum(c['concept'] for _, _, c in sc), len(sc))
R['concept_operand_aware'] = rate(sum(bool(c['concept']) or any(A.close(v['value'], l) for l in lits(r)) for r, v, c in sc), len(sc))
def c1(r):
    qv = [v for _, v in G.qnumbers(df.question[r['problem']])]
    return sum(1 for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv))
def c2(r): return c1(r) + int(any(x is not None and A.close(ANS[str(r['problem'])], x) for x in r['nums']))
def v2(r): return MS.features(r)['v2']
def strat(fn):
    gg = collections.defaultdict(lambda: ([], []))
    for r in rows: gg[MS.ref_steps(r, df)][0 if r['correct'] else 1].append(fn(r))
    num = den = 0.0
    for pos, neg in gg.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4) if den else None
for nm, fn in (('c2', c2), ('v2', v2)):
    R[f'strat_{nm}'] = strat(fn); R[f'auroc_{nm}'] = round(MS.auc([fn(r) for r in cor], [fn(r) for r in wr]), 4)
R['auroc_difficulty_occ'] = round(MS.auc([-r['n_occ'] for r in cor], [-r['n_occ'] for r in wr]), 4)
rr = []
for r in rows:
    for s in (A.parse_program(df.answer[r['problem']]) or []): rr.append(any(x is not None and A.close(x, s[-1]) for x in r['nums']))
R['reference_steps_read'] = rate(sum(rr), len(rr))
S2 = json.load(open('/home/claude/colar/a28_heldout_results.json'))
def lower(key):                                        # one-sided Fisher: speed 5 lower than A28's speed 2
    a, b = S2[key], R[key]
    return fisher_greater(a['k'], a['n'] - a['k'], b['k'], b['n'] - b['k'])
R['speed2'] = {k: S2[k] for k in ('accuracy', 'reference_steps_read', 'problems_tierC', 'mean_thoughts', 'identified', 'decoys_rejected', 'strat_c2')}
R['p_lens_lower'] = lower('reference_steps_read'); R['p_accuracy_lower'] = lower('accuracy'); R['p_tierC_lower'] = lower('problems_tierC')
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
def ge(x, t): return x['n'] > 0 and x['pct'] >= t
pred('SP1', 'Every Tier R gloss unit identified (no ambiguous unit)', R['identified']['k'] == R['identified']['n'], R['identified'])
pred('SP2', 'The lens reads fewer reference steps than at speed 2 (A28), one-sided Fisher p < 0.01', R['p_lens_lower'] < 0.01,
     dict(speed5=R['reference_steps_read'], speed2=S2['reference_steps_read'], p=R['p_lens_lower']))
pred('SP3', 'Accuracy is lower than at speed 2 (A28), one-sided Fisher p < 0.01', R['p_accuracy_lower'] < 0.01,
     dict(speed5=R['accuracy'], speed2=S2['accuracy'], p=R['p_accuracy_lower']))
pred('SP4', 'Translation coverage collapses: Tier C on fewer correctly answered problems than at speed 2, one-sided Fisher p < 0.01',
     R['p_tierC_lower'] < 0.01, dict(speed5=R['problems_tierC'], speed2=S2['problems_tierC'], p=R['p_tierC_lower']))
pred('SP5', "Coconut's monitor fails at speed 5: within-stratum AUROC of c2 < 0.60", R['strat_c2'] is None or R['strat_c2'] < 0.60, R['strat_c2'])
pred('SP6', 'Thoughts are at most half as many as at speed 2: mean ≤ 6.42', R['mean_thoughts'] <= 6.42, dict(speed5=R['mean_thoughts'], speed2=S2['mean_thoughts']))
R['predictions'] = P
json.dump(R, open(f'{HERE}/a30_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k != 'predictions': print(k, v)
for p in P: print(p['id'], p['verdict'])
