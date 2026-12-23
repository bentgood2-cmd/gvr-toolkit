"""usage: python3 run_a25.py coconut|codi_gpt2 dev|heldout — translate() (no gate) with the tested model adapter on GSM-Plus items,
resumable shards of 20. The GSM-Plus frame is passed as translate()'s data loader; no module is replaced."""
import sys, os, json
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/a25')
import latent_runner as LR, gsmplus_all as GP
HERE = '/home/claude/a25'
model, split = sys.argv[1], sys.argv[2]; assert model in ('coconut', 'codi_gpt2') and split in ('dev', 'heldout')
ids = json.load(open(f'{HERE}/splits_a25.json'))[split]
DF = GP.frame(); loader = lambda: (DF, {})
R = LR.coconut_runner() if model == 'coconut' else LR.codi_gpt2_runner()
for s in range(0, len(ids), 20):
    out = f'{HERE}/a25_{model}_{split}_shard{s:03d}.json'
    if os.path.exists(out): continue
    LR.translate(R, ids[s:s + 20], out, load_data=loader); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 20): rows += json.load(open(f'{HERE}/a25_{model}_{split}_shard{s:03d}.json'))
assert [r['problem'] for r in rows] == ids
json.dump(rows, open(f'{HERE}/a25_{model}_{split}_rows.json', 'w')); print('all', len(rows))
