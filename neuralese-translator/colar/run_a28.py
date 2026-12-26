"""usage: python3 run_a28.py dev|heldout — translate_dyn (no gate) with the CoLaR adapter, resumable shards of 10."""
import sys, os, json, torch
sys.path.insert(0, '/home/claude/colar'); import colar_runner as CR
torch.set_num_threads(2); HERE = '/home/claude/colar'
split = sys.argv[1]; ids = json.load(open(f'{HERE}/splits_a28.json'))[split]
R = CR.ColarRunner()
for s in range(0, len(ids), 10):
    out = f'{HERE}/a28_{split}_shard{s:03d}.json'
    if os.path.exists(out): continue
    CR.translate_dyn(R, ids[s:s + 10], out); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 10): rows += json.load(open(f'{HERE}/a28_{split}_shard{s:03d}.json'))
assert [r['problem'] for r in rows] == ids
json.dump(rows, open(f'{HERE}/a28_{split}_rows.json', 'w')); print('all', len(rows))
