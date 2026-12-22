"""Run translate() (no gate) with the Coconut adapter on the A21 held-out set, resumable shards of 20."""
import sys, os, json
sys.path.insert(0, '/home/claude/coconut')
import latent_runner as LR
HERE = '/home/claude/coconut'
R = LR.coconut_runner()
ids = json.load(open(f'{HERE}/splits_a21.json'))['heldout21']
for s in range(0, len(ids), 20):
    out = f'{HERE}/a21_heldout_shard{s:03d}.json'
    if os.path.exists(out): continue
    LR.translate(R, ids[s:s + 20], out); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 20): rows += json.load(open(f'{HERE}/a21_heldout_shard{s:03d}.json'))
json.dump(rows, open(f'{HERE}/a21_heldout_rows.json', 'w')); print('all', len(rows))
