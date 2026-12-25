"""Post-hoc exploration (A28 held-out, after scoring): what are the verified (Tier C) values that are not reference step results?"""
import sys, json, collections
sys.path.insert(0, '/home/claude/codi_real'); import audit as A, audit9 as G
rows = json.load(open('/home/claude/colar/a28_heldout_rows.json')); df, _ = A.load_data(); cat = collections.Counter(); ex = []
for r in rows:
    if not r['correct']: continue
    q = df.question[r['problem']]; qv = [v for _, v in G.qnumbers(q)]; st = A.parse_program(df.answer[r['problem']]); vals = [s[1] for s in st] if st else []
    for v in r['values']:
        for c in v['candidates']:
            if not (c['tierR'] and c.get('tierC')) or c['concept'] is not False: continue
            N = v['value']
            if any(A.close(N, x) for x in qv): k = 'copy of a question number'
            elif any(A.close(N, x) for x in vals): k = 'reference result, other twin predictions'
            elif any(str(int(N)) in str(int(x)) for x in vals if N == int(N) and x == int(x) and N >= 1): k = 'digit chunk of a reference result'
            else: k = 'other'
            cat[k] += 1; ex.append((r['problem'], N, c['expr'], k))
print(dict(cat), sum(cat.values())); [print(e) for e in ex[:12]]
json.dump(dict(categories=dict(cat), examples=ex), open('/home/claude/colar/a28_exploratory_concept.json', 'w'), indent=1)
