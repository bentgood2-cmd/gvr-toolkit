"""usage: python3 run_a23.py dev|heldout — translate() (no gate) with the Coconut adapter on SVAMP, resumable shards of 20.
SVAMP is passed as translate()'s data loader; no module is replaced."""
import sys, os, json
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/svamp_round')
import latent_runner as LR, svamp_data as SD
HERE = '/home/claude/a23'
split = sys.argv[1]
DF = SD.frame(); loader = lambda: (DF, {})
R = LR.coconut_runner()
sp = json.load(open(f'{HERE}/splits_a23.json')); ids = sp['dev'] if split == 'dev' else sp['heldout23']
for s in range(0, len(ids), 20):
    out = f'{HERE}/a23_{split}_shard{s:03d}.json'
    if os.path.exists(out): continue
    LR.translate(R, ids[s:s + 20], out, load_data=loader); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 20): rows += json.load(open(f'{HERE}/a23_{split}_shard{s:03d}.json'))
json.dump(rows, open(f'{HERE}/a23_{split}_rows.json', 'w')); print('all', len(rows))
