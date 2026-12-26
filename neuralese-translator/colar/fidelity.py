"""Development: CoLaR (bf16, thinking speed 2) on GSM8k test 0-299: accuracy, thought counts, lens readability."""
import sys, json, time, torch
sys.path.insert(0, '/home/claude/colar'); import colar_runner as CR, audit as A
torch.set_num_threads(2); df, _ = A.load_data(); R = CR.ColarRunner(); rows = []; t0 = time.time()
for i in range(300):
    R.n_lat = None; pkv, h0 = R.prefix(df.question[i]); y, feds, lin = R.tail(pkv, h0)
    st = A.parse_program(df.answer[i]); ref = [s[-1] for s in st] if st else []
    nums = [R.lens_num(v) for v in lin]
    rows.append(dict(i=i, correct=A.close(y, A.gold_of(df, i)), answer=y, n=len(feds), nums=nums,
                     ref_read=[any(x is not None and A.close(x, r) for x in nums) for r in ref]))
json.dump(rows, open('/home/claude/colar/fidelity_dev.json', 'w'))
acc = sum(r['correct'] for r in rows); rr = [x for r in rows for x in r['ref_read']]
print('accuracy', acc, '/ 300; mean thoughts', round(sum(r['n'] for r in rows) / 300, 2), '; problems with a readable number',
      sum(any(x is not None for x in r['nums']) for r in rows), '; reference steps read', sum(rr), '/', len(rr), '; sec', round(time.time() - t0))
