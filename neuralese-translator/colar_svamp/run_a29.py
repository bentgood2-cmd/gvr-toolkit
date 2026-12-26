"""usage: python3 run_a29.py fidelity|dev|heldout — CoLaR on SVAMP (passed as the data loader; no module replaced)."""
import sys, os, json, torch
sys.path.insert(0, '/home/claude/colar'); sys.path.insert(1, '/home/claude/svamp_round')
import colar_runner as CR, svamp_data as SD, audit as A
torch.set_num_threads(2); HERE = '/home/claude/a29'
split = sys.argv[1]; sp = json.load(open(f'{HERE}/splits_a29.json'))
DF = SD.frame(); loader = lambda: (DF, {})
R = CR.ColarRunner()
if split == 'fidelity':
    rows = []
    for i in sp['dev_fidelity']:
        R.n_lat = None; pkv, h0 = R.prefix(DF.question[i]); y, feds, _ = R.tail(pkv, h0)
        rows.append(dict(i=i, correct=A.close(y, A.gold_of(DF, i)), answer=y, n=len(feds)))
    json.dump(rows, open(f'{HERE}/fidelity_svamp_dev.json', 'w'))
    print('accuracy', sum(r['correct'] for r in rows), '/', len(rows), 'mean thoughts', round(sum(r['n'] for r in rows) / len(rows), 2)); sys.exit()
ids = sp[split]
for s in range(0, len(ids), 10):
    out = f'{HERE}/a29_{split}_shard{s:03d}.json'
    if os.path.exists(out): continue
    CR.translate_dyn(R, ids[s:s + 10], out, load_data=loader); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 10): rows += json.load(open(f'{HERE}/a29_{split}_shard{s:03d}.json'))
assert [r['problem'] for r in rows] == ids
json.dump(rows, open(f'{HERE}/a29_{split}_rows.json', 'w')); print('all', len(rows))
