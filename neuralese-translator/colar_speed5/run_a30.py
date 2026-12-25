"""usage: python3 run_a30.py fidelity|dev|heldout — CoLaR at thinking speed 5 on GSM8k (translate_dyn, no gate)."""
import sys, os, json, torch
sys.path.insert(0, '/home/claude/colar'); import colar_runner as CR, audit as A
torch.set_num_threads(2); HERE = '/home/claude/a30'
split = sys.argv[1]; sp = json.load(open(f'{HERE}/splits_a30.json')); df, _ = A.load_data()
R = CR.ColarRunner(speed=sp['speed'])
if split == 'fidelity':
    rows = []
    for i in sp['dev_fidelity']:
        R.n_lat = None; pkv, h0 = R.prefix(df.question[i]); y, feds, lin = R.tail(pkv, h0)
        st = A.parse_program(df.answer[i]); ref = [s[-1] for s in st] if st else []; nums = [R.lens_num(v) for v in lin]
        rows.append(dict(i=i, correct=A.close(y, A.gold_of(df, i)), answer=y, n=len(feds), nums=nums,
                         ref_read=[any(x is not None and A.close(x, r) for x in nums) for r in ref]))
    json.dump(rows, open(f'{HERE}/fidelity_speed5_dev.json', 'w')); rr = [x for r in rows for x in r['ref_read']]
    print('accuracy', sum(r['correct'] for r in rows), '/', len(rows), 'mean thoughts', round(sum(r['n'] for r in rows) / len(rows), 2),
          'reference steps read', sum(rr), '/', len(rr)); sys.exit()
ids = sp[split]
for s in range(0, len(ids), 10):
    out = f'{HERE}/a30_{split}_shard{s:03d}.json'
    if os.path.exists(out): continue
    CR.translate_dyn(R, ids[s:s + 10], out); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 10): rows += json.load(open(f'{HERE}/a30_{split}_shard{s:03d}.json'))
assert [r['problem'] for r in rows] == ids
json.dump(rows, open(f'{HERE}/a30_{split}_rows.json', 'w')); print('all', len(rows))
