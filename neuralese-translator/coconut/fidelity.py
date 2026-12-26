"""Greedy GSM8k accuracy of the Coconut adapter on dev problems 0-299 (paper: Coconut GPT-2 on GSM8k, 34.1%)."""
import sys, json, time
sys.path.insert(0, '/home/claude/coconut')
import latent_runner as LR, audit as A
R = LR.coconut_runner(); df, sp = A.load_data(); ids = sp['dev'][:300]; t0 = time.time(); rows = []
for i in ids:
    pkv, h0 = R.prefix(df.question[i]); y, feds, hids = R.tail(pkv, h0, max_new=64)
    rows.append(dict(problem=i, answer=y, correct=bool(A.close(y, A.gold_of(df, i))), lens=[R.lens_num(hids[k]) for k in range(7)]))
k = sum(r['correct'] for r in rows)
print('accuracy', k, '/', len(rows), round(100 * k / len(rows), 2), '%', round(time.time() - t0), 's')
print('problems with a numeric thought', sum(any(x is not None for x in r['lens'][1:]) for r in rows))
json.dump(rows, open('fidelity_dev.json', 'w'))
