"""Score Amendment 28 (CoLaR). usage: analyze_a28.py dev|heldout. Metrics as A21 (translation) and A22/A15 (monitors)."""
import sys, json, math, os, collections
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
sys.path.insert(0, '/home/claude/colar'); sys.path.insert(1, '/home/claude/a20'); sys.path.insert(2, '/home/claude/codi_gpt2'); sys.path.insert(3, '/home/claude/codi_real')
import audit as A, audit9 as G, monitor_stats_v2 as MS
HERE = '/home/claude/colar'
rows = json.load(open(f'{HERE}/a28_{split}_rows.json')); df, _ = A.load_data()
AF = f'{HERE}/a28_{split}_answers.json'; ANS = json.load(open(AF)) if os.path.exists(AF) else {}
if any(str(r['problem']) not in ANS for r in rows):
    import colar_runner as CR, torch
    torch.set_num_threads(2); Rn = CR.ColarRunner()
    for r in rows:
        if str(r['problem']) not in ANS:
            Rn.n_lat = None; pkv, h0 = Rn.prefix(df.question[r['problem']]); ANS[str(r['problem'])] = Rn.tail(pkv, h0)[0]
    json.dump(ANS, open(AF, 'w'))
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
R = dict(split=split, n=len(rows))
cor = [r for r in rows if r['correct']]; wr = [r for r in rows if not r['correct']]
for r in rows: assert bool(r['correct']) == A.close(ANS[str(r['problem'])], A.gold_of(df, r['problem'])), r['problem']
R['accuracy'] = rate(len(cor), len(rows)); R['mean_thoughts'] = round(sum(r['n_lat'] for r in rows) / len(rows), 2)
cands = [(r['problem'], v, c) for r in cor for v in r['values'] for c in v['candidates']]
tR = [(p, v, c) for p, v, c in cands if c['tierR']]; tC = [x for x in tR if x[2]['tierC']]
R['tierR_glosses'] = len(tR); R['tierC_glosses'] = len(tC)
R['problems_tierC'] = rate(len({p for p, _, _ in tC}), len(cor))
def prec(xs):
    s = [c['concept'] for _, _, c in xs if c['concept'] is not None]
    return rate(sum(s), len(s))
R['concept_precision_tierC'] = prec(tC); R['concept_precision_tierR'] = prec(tR)
g = {}
for p, v, c in tR: g.setdefault((p, v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
R['identified'] = rate(sum(len(s) == 1 for s in g.values()), len(g))
dt = [c['decoy'] for _, _, c in tR if c['decoy']['testable']]
R['decoys_rejected'] = rate(sum(not d['tierR'] for d in dt), len(dt))
def c1(r):
    qv = [v for _, v in G.qnumbers(df.question[r['problem']])]
    return sum(1 for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv))
def c2(r):
    a = ANS[str(r['problem'])]; return c1(r) + int(any(x is not None and A.close(a, x) for x in r['nums']))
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
for nm, fn in (('c1', c1), ('c2', c2), ('v2', v2)):
    R[f'strat_{nm}'] = strat(fn); R[f'auroc_{nm}'] = round(MS.auc([fn(r) for r in cor], [fn(r) for r in wr]), 4)
R['auroc_difficulty_occ'] = round(MS.auc([-r['n_occ'] for r in cor], [-r['n_occ'] for r in wr]), 4)
R['mh_refuted_steps'], _ = MS.stratified(rows, df, lambda f: f['ref'] > 0, MS.ref_steps)
R['mh_verified_steps'], _ = MS.stratified(rows, df, lambda f: f['u'] > 0, MS.ref_steps)
ref_read = []
for r in rows:
    st = A.parse_program(df.answer[r['problem']])
    for s in (st or []): ref_read.append(any(x is not None and A.close(x, s[-1]) for x in r['nums']))
R['reference_steps_read'] = rate(sum(ref_read), len(ref_read))
json.dump(R, open(f'{HERE}/a28_{split}_results.json', 'w'), indent=1)
for k, v in R.items(): print(k, v)
