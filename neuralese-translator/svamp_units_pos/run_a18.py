"""Run the frozen gate-free translator (audit16) on CODI-Llama over the A18 held-out SVAMP problems, resumable shards of 20."""
import sys, os, json
sys.path.insert(0, '/home/claude/svamp_round'); sys.path.insert(0, '/home/claude/codi_real')
import svamp_shim, torch
import audit16 as S, codi_model as C
assert C.__name__ == 'codi_model'
HERE = '/home/claude/a18'
torch.set_num_threads(2); M = C.load()
ids = json.load(open(f'{HERE}/splits_a18.json'))['heldout_llama18']
for s in range(0, len(ids), 20):
    out = f'{HERE}/a18_heldout_shard{s:03d}.json'
    if os.path.exists(out): continue
    S.audit16(M, ids[s:s + 20], out); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 20): rows += json.load(open(f'{HERE}/a18_heldout_shard{s:03d}.json'))
json.dump(rows, open(f'{HERE}/a18_heldout_rows.json', 'w')); print('all', len(rows))
