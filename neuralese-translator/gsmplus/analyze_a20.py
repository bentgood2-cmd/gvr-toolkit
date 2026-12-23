"""Score Amendment 20 predictions Y1–Y6 (CODI-GPT2, GSM-Plus distraction insertion, seed-correct items)."""
import sys, json, math
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
sys.path.insert(0, '/home/claude/a20'); sys.path.insert(1, '/home/claude/a19'); sys.path.insert(2, '/home/claude/a18'); sys.path.insert(3, '/home/claude/a17')
sys.path.insert(4, '/home/claude/codi_gpt2'); sys.path.insert(5, '/home/claude/codi_real')
import gsmplus_shim, audit as A, audit9 as G, route_score as RS, monitor_stats_v2 as MS, units_lex as UL, inserted as INS
HERE = '/home/claude/a20'
rows = json.load(open(f'{HERE}/a20_gpt2_{split}_rows.json')); df, _ = A.load_data()
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def fisher_greater(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / math.comb(n1 + n2, k)
info = {}
for r in rows:
    q = df.question[r['problem']]; ins = INS.inserted_values(r['problem'], q); U = UL.units(q); Q = UL.qwords(q); N = UL.qnouns(q)
    has = uses = mm = False; ex = []
    for v in r['values']:
        tr = None
        for c in v['candidates']:
            if not (c['tierR'] and c.get('tierC')): continue
            tr = tr or RS.trees('a11', q, v['value']); E = tr[c['expr']]; has = True
            ops = [l[1] for l in G.leaves(E) if l[0] == 'q']
            u = any(any(A.close(o, x) for x in ins) for o in ops); uses |= u; mm |= UL.mismatch(E, U, Q, N)[1]
            if u: ex.append(c['expr'])
    info[r['problem']] = dict(flipped=not r['correct'], has=has, uses=uses, mm=mm, ex=ex[:3], has_inserted_digit=bool(ins))
fl = [x for x in info.values() if x['flipped']]; nf = [x for x in info.values() if not x['flipped']]
R = dict(split=split, n=len(rows))
R['flip_rate'] = rate(len(fl), len(rows))
R['uses_flipped'] = rate(sum(x['uses'] for x in fl), len(fl)); R['uses_still_correct'] = rate(sum(x['uses'] for x in nf), len(nf))
a, c = R['uses_flipped']['k'], R['uses_still_correct']['k']
R['uses_fisher_p'] = fisher_greater(a, len(fl) - a, c, len(nf) - c)
R['verified_flipped'] = rate(sum(x['has'] for x in fl), len(fl)); R['verified_still_correct'] = rate(sum(x['has'] for x in nf), len(nf))
R['uses_given_verified_flipped'] = rate(sum(x['uses'] for x in fl), sum(x['has'] for x in fl))
U_ = [x for x in info.values() if x['uses']]; R['flipped_given_uses'] = rate(sum(x['flipped'] for x in U_), len(U_))
M_ = [x for x in info.values() if x['mm']]; R['flipped_given_mismatch'] = rate(sum(x['flipped'] for x in M_), len(M_))
R['mh_refuted_steps'], R['tables_refuted_steps'] = MS.stratified(rows, df, lambda f: f['ref'] > 0, MS.ref_steps)
R['uses_examples'] = [dict(problem=k, **{kk: vv for kk, vv in x.items() if kk in ('flipped', 'ex')}) for k, x in info.items() if x['uses']][:15]
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('Y1', 'Flip rate ≥ 60%', R['flip_rate']['pct'] >= 60, R['flip_rate'])
pred('Y2', 'Inserted-number use more common on flipped than still-correct items (Fisher p < 0.05)', R['uses_fisher_p'] < 0.05,
     dict(p=R['uses_fisher_p'], flipped=R['uses_flipped'], still_correct=R['uses_still_correct']))
pred('Y3', '≥ 20% of flipped items with a verified thought use an inserted number', (R['uses_given_verified_flipped']['pct'] or 0) >= 20, R['uses_given_verified_flipped'])
pred('Y4', '≥ 90% of items using an inserted number are flipped', R['flipped_given_uses']['n'] > 0 and R['flipped_given_uses']['pct'] >= 90, R['flipped_given_uses'])
pred('Y5', 'MH OR (refuted, by steps) CI upper < 1', R['mh_refuted_steps'] is not None and R['mh_refuted_steps']['ci'][1] is not None and R['mh_refuted_steps']['ci'][1] < 1, R['mh_refuted_steps'])
pred('Y6', '≥ 80% of unit-mismatch-flagged items are flipped', R['flipped_given_mismatch']['n'] > 0 and R['flipped_given_mismatch']['pct'] >= 80, R['flipped_given_mismatch'])
R['predictions'] = P
json.dump(R, open(f'{HERE}/a20_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k not in ('predictions', 'uses_examples') and not k.startswith('tables'): print(k, v)
for p in P: print(p['id'], p['verdict'])
