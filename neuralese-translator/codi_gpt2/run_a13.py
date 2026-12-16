"""Run the frozen A11 translator (audit11.py) on CODI-GPT2. usage: python3 run_a13.py dev START N | heldout13"""
import gpt2_shim, json, os, sys, torch
import audit11 as U, codi_model as C
assert C.__name__ == 'codi_gpt2_model'
HERE = '/home/claude/codi_gpt2'
torch.set_num_threads(2)
M = C.load()
if sys.argv[1] == 'dev':
    sp = json.load(open('/home/claude/codi_real/splits.json')); s, n = int(sys.argv[2]), int(sys.argv[3])
    U.audit11(M, sp['dev'][s:s + n], f'{HERE}/a13_dev_rows.json')
else:
    held = json.load(open(f'{HERE}/splits_a13.json'))['heldout13']
    for s in range(0, len(held), 20):
        out = f'{HERE}/a13_heldout_shard{s:03d}.json'
        if os.path.exists(out): continue
        U.audit11(M, held[s:s + 20], out); print('shard', s, 'done', flush=True)
    rows = []
    for s in range(0, len(held), 20): rows += json.load(open(f'{HERE}/a13_heldout_shard{s:03d}.json'))
    json.dump(rows, open(f'{HERE}/a13_heldout_rows.json', 'w')); print('all', len(rows))
