import sys, json, math
sys.path.insert(0, '/home/claude/a17'); sys.path.insert(0, '/home/claude/svamp_round'); sys.path.insert(1, '/home/claude/codi_real')
import svamp_shim, audit as A, route_score as RS, distractor as DS, units as UN
df, _ = A.load_data()
def run(rows, label):
    U = {}; gl = []
    for r in rows:
        q = df.question[r['problem']]; Uq = UN.units(q); st = A.parse_program(df.answer[r['problem']])
        lits = DS.ref_literals(st) if st else []
        for v in r['values']:
            tr = RS.trees('a11', q, v['value'])
            for c in v['candidates']:
                if not (c['tierR'] and c.get('tierC')): continue
                E = tr[c['expr']]; mm = UN.mismatch(E, Uq, UN.qwords(q))[1]
                ops = [l[1] for l in G.leaves(E) if l[0] == 'q']
                dis = any(not any(A.close(o, l) for l in lits) for o in ops)
                U.setdefault((r['problem'], v['value'], tuple(c['own_carriers'])), []).append((mm, dis, r['correct']))
    k = lambda f: [u for u in U.values() if f(u)]
    def share(c, idx): xs = [u for u in U.values() if u[0][2] == c]; return f"{sum(any(t[idx] for t in u) for u in xs)}/{len(xs)}"
    mmU = [u for u in U.values() if any(t[0] for t in u)]
    agree = sum(any(t[1] for t in u) for u in mmU)
    print(f'{label:22s} mismatch units: wrong {share(False,0)} right {share(True,0)} | distractor: wrong {share(False,1)} right {share(True,1)} | mismatch units that use a distractor {agree}/{len(mmU)}')
import audit9 as G
for f, lab in (('/home/claude/svamp_round/a16_gpt2_heldout_rows.json', 'GPT-2 SVAMP 900'), ('/home/claude/svamp_round/a16_gpt2_dev_rows.json', 'GPT-2 SVAMP dev 100'),
               ('/home/claude/svamp_round/a16_llama_heldout_rows.json', 'Llama SVAMP 120')):
    run(json.load(open(f)), lab)
