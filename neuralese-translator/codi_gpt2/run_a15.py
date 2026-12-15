"""Run audit14 (frozen) on the A15 split, resumable in shards of 20."""
import gpt2_shim, json, os, torch
import audit14 as Q, codi_model as C
HERE = '/home/claude/codi_gpt2'
torch.set_num_threads(2); M = C.load()
held = json.load(open(f'{HERE}/splits_a15.json'))['heldout15']
for s in range(0, len(held), 20):
    out = f'{HERE}/a15_heldout_shard{s:03d}.json'
    if os.path.exists(out): continue
    Q.audit14(M, held[s:s + 20], out); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(held), 20): rows += json.load(open(f'{HERE}/a15_heldout_shard{s:03d}.json'))
json.dump(rows, open(f'{HERE}/a15_heldout_rows.json', 'w')); print('all', len(rows))
