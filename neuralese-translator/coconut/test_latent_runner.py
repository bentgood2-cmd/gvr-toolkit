"""translate() with a CODI-GPT2 adapter must reproduce A14's frozen rows (audit14 on CODI-GPT2) exactly, row for row."""
import sys, json
sys.path.insert(0, '/home/claude/coconut')
import latent_runner as LR
ids = json.load(open('/home/claude/codi_gpt2/splits_a14.json'))['heldout14'][:6]
frozen = {r['problem']: r for r in json.load(open('/home/claude/codi_gpt2/a14_heldout_rows.json'))}
R = LR.codi_gpt2_runner()
rows = LR.translate(R, ids, '/tmp/lr_check.json', log=False)
rows = json.load(open('/tmp/lr_check.json'))
for r in rows:
    assert r == frozen[r['problem']], r['problem']
print('identical rows:', len(rows), '| with translated values:', sum(bool(r['values']) for r in rows))
print('ALL PASS')
