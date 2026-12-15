"""Score Amendment 8 predictions H1–H5 from a8_<split>_rows.json, with Wilson 95% intervals. Writes a8_<split>_results.json."""
import json, math, sys
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
rows = json.load(open(f'/home/claude/codi_real/a8_{split}_rows.json'))
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
R = dict(split=split, n=len(rows))
base = [r for r in rows if r['correct'] and r['program_ok']]
tf = [r for r in base if r.get('twin_found')]; tc = [r for r in tf if r['twin']['correct']]
R['base_accuracy'] = rate(sum(r['correct'] for r in rows), len(rows))
R['base_correct_with_program'] = len(base)
R['twin_found'] = rate(len(tf), len(base)); R['twin_correct_given_found'] = rate(len(tc), len(tf)); R['valid_twin'] = rate(len(tc), len(base))
R['t_all_equals_twin'] = rate(sum(r['t_all']['equals_twin'] for r in tc), len(tc))
R['t_all_equals_base'] = rate(sum(r['t_all']['equals_base'] for r in tc), len(tc))
ch = [r for r in tc if not r['t_all']['equals_base']]
R['t_all_twin_given_changed'] = rate(sum(r['t_all']['equals_twin'] for r in ch), len(ch))
G = [g for r in tc for g in r['glosses'] if 'skipped' not in g and g.get('implied') is not None]
R['glosses'] = len(G); R['glosses_skipped'] = sum(1 for r in tc for g in r['glosses'] if 'skipped' in g)
for k in ('t_carriers', 't_single', 'd_carriers'):
    xs = [g[k] for g in G if g[k] is not None]
    R[k] = dict(implied=rate(sum(x['implied'] for x in xs), len(xs)), changed=rate(sum(x['changed'] for x in xs), len(xs)))
pair = [g for g in G if g['d_carriers'] is not None]
tw = sum(g['t_carriers']['implied'] for g in pair); dn = sum(g['d_carriers']['implied'] for g in pair)
only_t = sum(g['t_carriers']['implied'] and not g['d_carriers']['implied'] for g in pair)
only_d = sum(g['d_carriers']['implied'] and not g['t_carriers']['implied'] for g in pair)
R['paired'] = dict(n=len(pair), twin=rate(tw, len(pair)), donor=rate(dn, len(pair)), only_twin=only_t, only_donor=only_d)
# exact two-sided sign (McNemar) test on discordant pairs
nd = only_t + only_d
R['paired']['mcnemar_p'] = None if nd == 0 else round(min(1.0, 2 * sum(math.comb(nd, x) for x in range(0, min(only_t, only_d) + 1)) / 2 ** nd), 6)
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('H1', 'T-all equals the twin answer on ≥ 50% of twin pairs', R['t_all_equals_twin']['pct'] >= 50, R['t_all_equals_twin'])
pred('H2', 'T-carriers reaches the implied answer more often than D-carriers (paired)', tw > dn, R['paired'])
pred('H3', 'T-single reaches the implied answer less often than T-carriers', R['t_single']['implied']['pct'] < R['t_carriers']['implied']['pct'],
     dict(single=R['t_single']['implied'], carriers=R['t_carriers']['implied']))
pred('H4', 'Among T-all patches that change the answer, ≥ 70% give exactly the twin answer', R['t_all_twin_given_changed']['pct'] >= 70, R['t_all_twin_given_changed'])
pred('H5', '≥ 90% of correct base problems yield a valid twin CODI answers correctly', R['valid_twin']['pct'] >= 90, R['valid_twin'])
R['predictions'] = P
json.dump(R, open(f'/home/claude/codi_real/a8_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k != 'predictions': print(k, v)
for p in P: print(p['id'], p['verdict'])
