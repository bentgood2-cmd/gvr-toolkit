"""usage: python3 run_a31.py dev|heldout — CoLaR (speed 2) on GSM-Plus items (frame passed as the data loader; no module replaced)."""
import sys, os, json, torch
sys.path.insert(0, '/home/claude/colar'); sys.path.insert(1, '/home/claude/a25')
import colar_runner as CR, gsmplus_all as GP
torch.set_num_threads(2); HERE = '/home/claude/a31'
split = sys.argv[1]; ids = json.load(open(f'{HERE}/splits_a31.json'))[split]
DF = GP.frame(); loader = lambda: (DF, {}); R = CR.ColarRunner()
for s in range(0, len(ids), 10):
    out = f'{HERE}/a31_{split}_shard{s:03d}.json'
    if os.path.exists(out): continue
    CR.translate_dyn(R, ids[s:s + 10], out, load_data=loader); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 10): rows += json.load(open(f'{HERE}/a31_{split}_shard{s:03d}.json'))
assert [r['problem'] for r in rows] == ids
json.dump(rows, open(f'{HERE}/a31_{split}_rows.json', 'w')); print('all', len(rows))
