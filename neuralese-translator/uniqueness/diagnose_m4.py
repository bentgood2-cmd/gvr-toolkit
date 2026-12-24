"""Development diagnosis: M4's one wrong acceptance on dev (under both the transplant and the uniqueness verifier).
Replicates score7's dev path for the uniqueness verifier (configured as score6 lines 14, 49, 86 do)."""
import torch, json, sys, pickle
ND = '/home/claude/gvr-toolkit/neuralese-translator'
sys.path.insert(0, f'{ND}/harness'); sys.path.insert(1, '/home/claude/a27')
import model as M, translator as T, grow3 as G3, verify_trans as VT, verify_unique as VU
from task_table import chain_table
torch.set_num_threads(2); torch.manual_seed(0)
model = M.GPT(); model.load_state_dict(torch.load(f'{ND}/results/model_table.pt')); model.eval()
probs = [tuple(p) for p in json.load(open(f'{ND}/data/dev.json'))]; gold = torch.tensor([chain_table(p) for p in probs])
st = pickle.load(open(f'{ND}/results/a7_dev_state_u4.pkl', 'rb')); chosen, voc, symmap, specs = st['chosen'], st['voc'], st['symmap'], st['specs']
pre, lat, y0 = T.encode(model, probs)
VT.CTX.update(lat=lat, host_probs=probs, host_pre=pre, same_split=True)
voc.activate(); T.consequence = G3.make_consequence(chosen, voc, specs)
T.Verifier = VU.VerifierU
out = T.translate(model, probs, None, use=('sub', 'int', 'trans')); acc = out['accepted']
def tv(k, v): return symmap[k].get(v, -2) if k in symmap else v
bad = [(i, k, int(acc[i, k])) for i in range(len(probs)) for k in range(3) if y0[i] == gold[i, 2] and acc[i, k] >= 0 and tv(k, int(acc[i, k])) != int(gold[i, k])]
print('symmap latents', list(symmap.keys()), 'chosen', {k: (c['E'] if c else None) for k, c in chosen.items()})
for i, k, v in bad:
    g = int(gold[i, k]); inv = {b: a for a, b in symmap.get(k, {}).items()}; gv = inv.get(g, g) if k in symmap else g
    print(dict(item=i, problem=probs[i], gold=gold[i].tolist(), latent=k + 1, accepted=v, accepted_means=tv(k, v), true=g, true_in_model_code=gv,
               source=out['src'][i][k]))
    for vv in (v, gv):
        r = VT.VerifierT.check_batch(out['ver'], probs, pre, y0, [(i, k, vv)], ('sub', 'int', 'trans'))[0]
        print('  check', vv, {x: r.get(x) for x in ('ok', 'sub', 'int', 'int_informative', 'trans', 'trans_hosts', 'trans_separated', '_hits', '_n')},
              'consequence', T.consequence(probs[i], k, vv))
