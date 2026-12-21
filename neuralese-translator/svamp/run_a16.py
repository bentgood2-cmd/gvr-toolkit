"""usage: python3 run_a16.py gpt2|llama dev|heldout — the frozen gate-free translator (audit16) on SVAMP, resumable shards of 20."""
import sys, os, json
model, split = sys.argv[1], sys.argv[2]
sys.path.insert(0, '/home/claude/svamp_round')
if model == 'gpt2':
    sys.path.insert(0, '/home/claude/codi_gpt2'); import gpt2_shim
else:
    sys.path.insert(0, '/home/claude/codi_real')
import svamp_shim, torch
import audit16 as S, codi_model as C
assert C.__name__ == ('codi_gpt2_model' if model == 'gpt2' else 'codi_model')
HERE = '/home/claude/svamp_round'
torch.set_num_threads(2); M = C.load()
sp = json.load(open(f'{HERE}/splits_a16.json'))
ids = sp['dev'] if split == 'dev' else sp['heldout_' + model]
if split == 'dev' and len(sys.argv) > 3: ids = ids[:int(sys.argv[3])]
for s in range(0, len(ids), 20):
    out = f'{HERE}/a16_{model}_{split}_shard{s:03d}.json'
    if os.path.exists(out): continue
    S.audit16(M, ids[s:s + 20], out); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 20): rows += json.load(open(f'{HERE}/a16_{model}_{split}_shard{s:03d}.json'))
json.dump(rows, open(f'{HERE}/a16_{model}_{split}_rows.json', 'w')); print('all', len(rows))
