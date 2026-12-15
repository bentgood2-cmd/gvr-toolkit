"""Resumable driver for the frozen audit.py: runs the held-out split in shards of 20 problems, one rows file per shard,
skipping shards already written. audit.py itself is unchanged (hash in MANIFEST_A7.sha256)."""
import json, os, sys, torch
sys.path.insert(0, '/home/claude/codi_real')
import audit as A, codi_model as C
torch.set_num_threads(2)
M = C.load()
sp = json.load(open('/home/claude/codi_real/splits.json'))
held = sp['heldout']
orig_load = A.load_data
for s in range(0, len(held), 20):
    out = f'/home/claude/codi_real/a7_heldout_shard{s:03d}.json'
    if os.path.exists(out): continue
    A.load_data = lambda s=s: (orig_load()[0], dict(sp, heldout_shard=held[s:s + 20]))
    A.audit(M, 'heldout_shard')
    os.replace('/home/claude/codi_real/a7_heldout_shard_rows.json', out)
    print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(held), 20): rows += json.load(open(f'/home/claude/codi_real/a7_heldout_shard{s:03d}.json'))
json.dump(rows, open('/home/claude/codi_real/a7_heldout_rows.json', 'w'))
print('all', len(rows))
