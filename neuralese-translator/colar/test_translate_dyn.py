"""translate_dyn must equal latent_runner.translate for a fixed-length runner (Coconut, two GSM8k dev problems)."""
import sys, json, torch
sys.path.insert(0, '/home/claude/colar'); import colar_runner as CR, latent_runner as LR
torch.set_num_threads(2)
R = LR.coconut_runner()
a = LR.translate(R, [0, 3], '/tmp/td_a.json', log=False); b = CR.translate_dyn(R, [0, 3], '/tmp/td_b.json', log=False)
assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), 'translate_dyn differs from translate'
print('PASS: identical rows for', len(a), 'problems,', sum(len(r['values']) for r in a), 'values')
