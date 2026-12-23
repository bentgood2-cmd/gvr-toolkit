"""usage: python3 run_a24.py gsm8k|svamp — translate() (no gate) with the Coconut adapter, resumable shards of 20.
GSM8k uses translate()'s default loader; SVAMP is passed as the data loader. No module is replaced."""
import sys, os, json
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/svamp_round'); sys.path.insert(2, '/home/claude/codi_real')
import latent_runner as LR, svamp_data as SD, audit as A
HERE = '/home/claude/a24'
ds = sys.argv[1]; assert ds in ('gsm8k', 'svamp')
ids = json.load(open(f'{HERE}/splits_a24.json'))[ds]
if ds == 'svamp':
    DF = SD.frame(); loader = lambda: (DF, {})
else:
    loader = A.load_data
R = LR.coconut_runner()
for s in range(0, len(ids), 20):
    out = f'{HERE}/a24_{ds}_shard{s:03d}.json'
    if os.path.exists(out): continue
    LR.translate(R, ids[s:s + 20], out, load_data=loader); print('shard', s, 'done', flush=True)
rows = []
for s in range(0, len(ids), 20): rows += json.load(open(f'{HERE}/a24_{ds}_shard{s:03d}.json'))
assert [r['problem'] for r in rows] == ids
json.dump(rows, open(f'{HERE}/a24_{ds}_rows.json', 'w')); print('all', len(rows))
