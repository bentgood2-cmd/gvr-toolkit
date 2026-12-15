"""Score Amendment 7 predictions G1–G9 from a7_<split>_rows.json, with Wilson 95% intervals. Writes a7_<split>_results.json."""
import json, math, sys

split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
rows = json.load(open(f'/home/claude/codi_real/a7_{split}_rows.json'))


def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]


def rate(k, n):
    return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))


R = dict(split=split, n=len(rows))
cor = [r for r in rows if r['correct']]
prog = [r for r in cor if r['program_ok']]
R['accuracy'] = rate(len(cor), len(rows))
R['program_ok_among_correct'] = rate(len(prog), len(cor))
R['decodable_among_correct'] = rate(sum(r['decodable'] for r in cor), len(cor))
G = [(r['problem'], g) for r in prog for g in r['glosses']]
R['glosses'] = len(G); R['problems_with_glosses'] = sum(1 for r in prog if r['glosses'])


def cond(key):
    xs = [g[key] for _, g in G if key in g]
    return dict(n=len(xs), sub=rate(sum(x['sub'] for x in xs), len(xs)), int=rate(sum(x['int'] for x in xs), len(xs)),
                ok=rate(sum(x['ok'] for x in xs), len(xs)), rejected=rate(sum(not x['ok'] for x in xs), len(xs)))


for key in ('single', 'carriers_res', 'fault_single', 'fault_carriers'):
    R[key] = cond(key)
sub_pass = [g['single'] for _, g in G if g['single']['sub']]
R['int_given_sub_single'] = rate(sum(x['int'] for x in sub_pass), len(sub_pass))

# change rates (single condition, unique per problem and thought)
same = [e for _, g in G for e in g['single']['log'] if e['kind'] == 'same']
alt = [e for _, g in G for e in g['single']['log'] if e['kind'] == 'alt']
R['change_same_donor'] = rate(sum(e['changed'] for e in same), len(same))
R['change_alt_donor'] = rate(sum(e['changed'] for e in alt), len(alt))
R['exact_implied_alt_donor'] = rate(sum(e['exact'] for e in alt), len(alt))
altc = [e for _, g in G for e in g['carriers_res']['log'] if e['kind'] == 'alt']
R['carriers_change_alt_donor'] = rate(sum(e['changed'] for e in altc), len(altc))
R['carriers_exact_implied_alt_donor'] = rate(sum(e['exact'] for e in altc), len(altc))

ab = [r['ablate'] for r in cor if 'ablate' in r]
R['zero_all_changed'] = rate(sum(a['zero_all_changed'] for a in ab), len(ab))
R['transplant_all_changed'] = rate(sum(a['transplant_all_changed'] for a in ab), len(ab))
R['zero_each_changed'] = [rate(sum(a['zero_each_changed'][k] for a in ab), len(ab)) for k in range(6)]
thought_hist = {}
for _, g in G: thought_hist[g['thought']] = thought_hist.get(g['thought'], 0) + 1
R['glosses_by_thought'] = dict(sorted(thought_hist.items()))

P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict=ok, observed=obs))
pred('G1', 'Accuracy between 45% and 65%', 45 <= R['accuracy']['pct'] <= 65, R['accuracy'])
pred('G2', '≥ 60% of correct problems decodable', R['decodable_among_correct']['pct'] >= 60, R['decodable_among_correct'])
pred('G3', 'Fewer than half of single-latent glosses pass', R['single']['ok']['k'] < 0.5 * R['single']['n'], R['single']['ok'])
pred('G4', 'Carriers condition passes a larger share than single', R['carriers_res']['ok']['k'] > R['single']['ok']['k'],
     dict(carriers=R['carriers_res']['ok'], single=R['single']['ok']))
pred('G5', 'Wrong-value faults rejected in ≥ 95% (both conditions)',
     all(R[k]['rejected']['k'] >= 0.95 * R[k]['n'] for k in ('fault_single', 'fault_carriers')),
     dict(single=R['fault_single']['rejected'], carriers=R['fault_carriers']['rejected']))
g6 = R['int_given_sub_single']
pred('G6', 'Among glosses passing V_sub, share passing V_int < 80%', 'not testable' if g6['n'] == 0 else g6['k'] < 0.8 * g6['n'], g6)
pred('G7', 'Zeroing all six latents changes the answer on ≥ 30% of problems', R['zero_all_changed']['pct'] >= 30, R['zero_all_changed'])
pred('G8', 'Zeroing any single latent changes the answer on < 25% of problems, every position',
     all(x['pct'] < 25 for x in R['zero_each_changed']), [x['pct'] for x in R['zero_each_changed']])
pred('G9', 'Different-value donor changes the answer more often than same-value donor (single)',
     R['change_alt_donor']['pct'] > R['change_same_donor']['pct'], dict(alt=R['change_alt_donor'], same=R['change_same_donor']))
for p in P:
    p['verdict'] = p['verdict'] if isinstance(p['verdict'], str) else ('confirmed' if p['verdict'] else 'falsified')
R['predictions'] = P
json.dump(R, open(f'/home/claude/codi_real/a7_{split}_results.json', 'w'), indent=1)
for k in ('accuracy', 'decodable_among_correct', 'zero_all_changed', 'transplant_all_changed', 'int_given_sub_single',
          'change_same_donor', 'change_alt_donor', 'exact_implied_alt_donor', 'carriers_change_alt_donor', 'carriers_exact_implied_alt_donor'):
    print(k, R[k])
print('zero_each', [x['pct'] for x in R['zero_each_changed']])
for k in ('single', 'carriers_res', 'fault_single', 'fault_carriers'): print(k, R[k])
print('glosses', R['glosses'], 'by thought', R['glosses_by_thought'])
for p in P: print(p['id'], p['verdict'])
