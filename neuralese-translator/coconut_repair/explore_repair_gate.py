"""Development exploration: repair rules Rb (latest c1 value) and Rf (largest c1 value), applied only when the decoded answer is not
among the thoughts AND the question has at most k numbers (gold-free gate), k in {2,3,4,5,6,inf}. Uses cached dev answers."""
import sys, json
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/svamp_round'); sys.path.insert(3, '/home/claude/codi_gpt2'); sys.path.insert(4, '/home/claude/codi_real')
import audit as A, audit9 as G, svamp_data as SD
C, S = '/home/claude/coconut', '/home/claude/a23'
SETS = dict(gsm8k=([f'{C}/a21_dev_rows.json', f'{C}/a21_heldout_rows.json', f'{C}/a22_heldout_rows.json'], A.load_data()[0]),
            svamp=([f'{S}/a23_dev_rows.json', f'{S}/a23_heldout_rows.json'], SD.frame()))
ANS = json.load(open('/home/claude/a24/a24_dev_answers.json')); OUT = {}
for name, (paths, df) in SETS.items():
    rows = sum((json.load(open(p)) for p in paths), []); res = {}
    for k in (2, 3, 4, 5, 6, 99):
        for rule in ('Rb', 'Rf'):
            t = dict(changed=0, w2r=0, r2w=0)
            for r in rows:
                i = r['problem']; g = A.gold_of(df, i); a = ANS[f'{name}:{i}']; ok = bool(r['correct'])
                qv = [v for _, v in G.qnumbers(df.question[i])]
                if len(qv) > k: continue
                nums = [x for x in r['nums'] if x is not None]
                if a is not None and any(A.close(a, x) for x in nums): continue
                c1v = [v for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv)]
                if not c1v: continue
                new = max(c1v, key=lambda v: max(v['carriers']))['value'] if rule == 'Rb' else max(v['value'] for v in c1v)
                if a is not None and A.close(new, a): continue
                nok = A.close(new, g); t['changed'] += 1; t['w2r'] += (not ok) and nok; t['r2w'] += ok and not nok
            t['net'] = t['w2r'] - t['r2w']; res[f'{rule}_k{k}'] = t
    qn = [len(G.qnumbers(df.question[r['problem']])) for r in rows]
    res['question_number_count_hist'] = {str(k): qn.count(k) for k in sorted(set(qn))}
    OUT[name] = res; print(name, json.dumps(res))
json.dump(OUT, open('/home/claude/a24/a24_exploratory_repair_gate.json', 'w'), indent=1)
