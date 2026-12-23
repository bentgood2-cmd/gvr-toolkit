"""Problem-level features for Amendment 17: v2 (A15) and v3 = v2 - (verified units with a unit mismatch). Gold-free."""
import sys
sys.path.insert(0, '/home/claude/a17'); sys.path.insert(0, '/home/claude/codi_gpt2'); sys.path.insert(1, '/home/claude/codi_real')
import audit as A, route_score as RS, monitor_stats as MS, units as UN


def features(r, df):
    f = MS.features(r); q = df.question[r['problem']]; U = UN.units(q); Q = UN.qwords(q); mm = set()
    for v in r['values']:
        tr = None
        for c in v['candidates']:
            if not (c['tierR'] and c.get('tierC')): continue
            tr = tr or RS.trees('a11', q, v['value'])
            if UN.mismatch(tr[c['expr']], U, Q)[1]: mm.add((v['value'], tuple(c['own_carriers'])))
    f['mm'] = len(mm); f['v3'] = f['v2'] - f['mm']
    return f
