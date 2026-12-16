"""Run the frozen audit11.py translator on the A12 held-out split, resumable in shards of 10 (audit11.py is not modified)."""
import json, os, sys, torch
sys.path.insert(0, '/home/claude/codi_real')
import audit11 as U, codi_model as C
HERE = '/home/claude/codi_real'
torch.set_num_threads(2)
M = C.load()
held = json.load(open(f'{HERE}/splits_a12.json'))['heldout12']
for s in range(0, len(held), 10):
    out = f'{HERE}/a12_heldout_shard{s:03d}.json'
    if os.path.exists(out): continue
    U.audit11(M, held[s:s + 10], out); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(held), 10): rows += json.load(open(f'{HERE}/a12_heldout_shard{s:03d}.json'))
json.dump(rows, open(f'{HERE}/a12_heldout_rows.json', 'w')); print('all', len(rows))
