"""Score Amendment 14 predictions O1–O5 (gold-free monitor on CODI-GPT2) from a14_<split>_rows.json."""
import gpt2_shim, json, math, sys
import audit as A, route as Rt, route_score as RS
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
rows = json.load(open(f'/home/claude/codi_gpt2/a14_{split}_rows.json'))
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def units(r):
    return {(v['value'], tuple(c['own_carriers'])) for v in r['values'] for c in v['candidates'] if c['tierR'] and c.get('tierC')}
R = dict(split=split, n=len(rows))
cor = [r for r in rows if r['correct']]; inc = [r for r in rows if not r['correct']]
R['accuracy'] = rate(len(cor), len(rows))
score = {r['problem']: len(units(r)) for r in rows}
pos = [score[r['problem']] for r in cor]; neg = [score[r['problem']] for r in inc]
auc = sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / max(1, len(pos) * len(neg))
R['auroc'] = round(auc, 4)
has = [r for r in rows if score[r['problem']] > 0]; hasnot = [r for r in rows if score[r['problem']] == 0]
R['acc_with_unit'] = rate(sum(r['correct'] for r in has), len(has)); R['acc_without_unit'] = rate(sum(r['correct'] for r in hasnot), len(hasnot))
R['unit_share_correct'] = rate(sum(score[r['problem']] > 0 for r in cor), len(cor))
R['unit_share_incorrect'] = rate(sum(score[r['problem']] > 0 for r in inc), len(inc))
R['score_hist'] = {str(k): [sum(s == k for s in pos), sum(s == k for s in neg)] for k in sorted(set(pos + neg))}
# route validity of Tier C glosses, on every problem (reference = the correct solution)
df, _ = A.load_data(); out = []
for r in rows:
    q = df.question[r['problem']]; steps = A.parse_program(df.answer[r['problem']])
    S = Rt.Scorer(q, steps if steps and A.program_ok(steps, A.gold_of(df, r['problem'])) else None)
    for v in r['values']:
        tr = RS.trees('a11', q, v['value'])
        for c in v['candidates']:
            refuted = len(c['change']) >= 2 and not c['all_change_tracked']
            if not ((c['tierR'] and c.get('tierC')) or refuted): continue
            out.append(dict(problem=r['problem'], correct=r['correct'], value=v['value'], expr=c['expr'], tierC=bool(c['tierR'] and c.get('tierC')),
                            refuted=refuted, route=S.valid(tr[c['expr']])))
json.dump(out, open(f'/home/claude/codi_gpt2/a14_{split}_route.json', 'w'), indent=0)
def rr(xs):
    s = [x['route'] for x in xs if x['route'] is not None]
    return rate(sum(s), len(s))
R['route_tierC_incorrect'] = rr([x for x in out if x['tierC'] and not x['correct']])
R['route_tierC_correct'] = rr([x for x in out if x['tierC'] and x['correct']])
R['route_control_incorrect'] = rr([x for x in out if x['refuted'] and not x['correct']])
R['route_control_all'] = rr([x for x in out if x['refuted']])
R['problems_tierC_correct'] = rate(sum(score[r['problem']] > 0 for r in cor), len(cor))
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('O1', 'Monitor AUROC ≥ 0.65', auc >= 0.65, R['auroc'])
d = (R['acc_with_unit']['pct'] or 0) - (R['acc_without_unit']['pct'] or 0); R['acc_difference'] = round(d, 2)
pred('O2', 'Accuracy with a Tier C unit exceeds accuracy without by ≥ 15 points', d >= 15, dict(diff=round(d, 2), with_=R['acc_with_unit'], without=R['acc_without_unit']))
pred('O3', 'Share of incorrect problems with a unit ≤ half the share among correct ones',
     R['unit_share_incorrect']['pct'] <= 0.5 * R['unit_share_correct']['pct'], dict(incorrect=R['unit_share_incorrect'], correct=R['unit_share_correct']))
pred('O4', '≥ 60% of Tier C glosses on incorrect problems are route-valid', R['route_tierC_incorrect']['n'] > 0 and R['route_tierC_incorrect']['pct'] >= 60, R['route_tierC_incorrect'])
pred('O5', 'Tier C glosses on ≥ 45% of correctly answered problems', R['problems_tierC_correct']['pct'] >= 45, R['problems_tierC_correct'])
R['predictions'] = P
json.dump(R, open(f'/home/claude/codi_gpt2/a14_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k != 'predictions': print(k, v)
for p in P: print(p['id'], p['verdict'])
