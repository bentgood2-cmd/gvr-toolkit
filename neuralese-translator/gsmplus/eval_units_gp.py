"""Unit-level mismatch contrast, precision vs reference distractors, and monitor AUROC with a given unit module (v2 or v3)."""
import sys, json, math, collections
sys.path.insert(0, '/home/claude/a20'); sys.path.insert(1, '/home/claude/a18'); sys.path.insert(2, '/home/claude/a17'); sys.path.insert(3, '/home/claude/svamp_round')
sys.path.insert(0, '/home/claude/codi_gpt2'); sys.path.insert(1, '/home/claude/codi_real')
import gsmplus_shim, audit as A, audit9 as G, route_score as RS, monitor_stats_v2 as MS, distractor as DS


def fisher_greater(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / math.comb(n1 + n2, k)


def evaluate(rows, UN):
    df, _ = A.load_data(); units = {}; mmp = collections.Counter()
    for r in rows:
        q = df.question[r['problem']]; U = UN.units(q); Q = UN.qwords(q); st = A.parse_program(df.answer[r['problem']])
        lits = DS.ref_literals(st) if st else []
        for v in r['values']:
            tr = None
            for c in v['candidates']:
                if not (c['tierR'] and c.get('tierC')): continue
                tr = tr or RS.trees('a11', q, v['value']); E = tr[c['expr']]
                ops = [l[1] for l in G.leaves(E) if l[0] == 'q']
                k = (r['problem'], v['value'], tuple(c['own_carriers']))
                u = units.setdefault(k, dict(correct=r['correct'], mm=False, dis=False))
                m = UN.mismatch(E, U, Q)[1]; u['mm'] |= m
                u['dis'] |= any(not any(A.close(o, l) for l in lits) for o in ops)
                if m: mmp[r['problem']] += 0; mmp.setdefault(r['problem'], 0)
    W = [u for u in units.values() if not u['correct']]; Rt = [u for u in units.values() if u['correct']]
    a, c = sum(u['mm'] for u in W), sum(u['mm'] for u in Rt)
    MM = [u for u in units.values() if u['mm']]
    out = dict(mm_wrong=(a, len(W)), mm_right=(c, len(Rt)), p=fisher_greater(a, len(W) - a, c, len(Rt) - c),
               precision=(sum(u['dis'] for u in MM), len(MM)))
    mmprob = {k[0] for k, u in units.items() if u['mm']}
    # monitor
    pos, neg, pos3, neg3 = [], [], [], []
    for r in rows:
        f = MS.features(r)
        n_mm = len({k for k, u in units.items() if k[0] == r['problem'] and u['mm']})
        (pos if r['correct'] else neg).append(f['v2']); (pos3 if r['correct'] else neg3).append(f['v2'] - n_mm)
    out['auroc_v2'] = round(MS.auc(pos, neg), 4); out['auroc_v3'] = round(MS.auc(pos3, neg3), 4)
    tabs = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rows: tabs[MS.ref_steps(r, df)][(0 if r['problem'] in mmprob else 2) + (0 if r['correct'] else 1)] += 1
    out['mh'] = MS.mantel_haenszel([tuple(t) for t in tabs.values()]); out['problems_with_mm'] = len(mmprob)
    return out
