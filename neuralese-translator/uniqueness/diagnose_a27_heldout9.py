"""Post-hoc exploration on heldout9 (now used): locate the uniqueness verifier's wrong acceptance. Copy of diagnose_a27.py with the A27 state and verifier.
Replicates harness/score6.py's held-out path. The harness is configured exactly as score6 does it (its lines 14, 49 and 86:
the transplant verifier class, the transplant host context, and the consequence function); nothing else is changed."""
import torch, json, sys, random, pickle
ND = '/home/claude/gvr-toolkit/neuralese-translator'
sys.path.insert(0, f'{ND}/harness'); sys.path.insert(1, '/home/claude/a27')
import model as M, translator as T, grow3 as G3, verify_trans as VT
import verify_unique as VU
T.Verifier = VU.VerifierU                                           # as score7 sets it for the uniqueness run
torch.set_num_threads(2); torch.manual_seed(0); SEED = 20261214
TAG, MODEL, SPLIT = sys.argv[1], sys.argv[2], sys.argv[3]
model = M.GPT(); model.load_state_dict(torch.load(f'{ND}/{MODEL}')); model.eval()
probs = [tuple(p) for p in json.load(open(f'{ND}/data/{SPLIT}.json'))]; gold = torch.tensor([M.chain(p) for p in probs])
st = pickle.load(open(f'{ND}/results/a7_dev_state_{TAG}.pkl', 'rb')); chosen, voc, symmap, specs = st['chosen'], st['voc'], st['symmap'], st['specs']
pre, lat, y0 = T.encode(model, probs)
dev_probs = [tuple(p) for p in json.load(open(f'{ND}/data/dev.json'))]; dev_pre, _, _ = T.encode(model, dev_probs)
VT.CTX.update(lat=lat, host_probs=dev_probs, host_pre=dev_pre, same_split=False)   # as score6 line 49
correct = y0 == gold[:, 2]
voc.activate(); T.consequence = G3.make_consequence(chosen, voc, specs)            # as score6 line 86
out = T.translate(model, probs, st['translator']['new'], use=('sub', 'int', 'trans'))
acc = out['accepted']; ver = out['ver']; NEW = ('sub', 'int', 'trans')
wrong = [(i, k) for i in correct.nonzero().flatten().tolist() for k in range(3) if acc[i, k] >= 0 and int(acc[i, k]) != int(gold[i, k])]
print('wrong acceptances', wrong)
def show(i, k, v, label):
    r = ver.check_batch(probs, pre, y0, [(i, k, v)], NEW)[0]
    print(label, dict(problem=probs[i], gold=gold[i].tolist(), model_answer=int(y0[i]), latent=k + 1, value=v,
                      consequence_of_value=T.consequence(probs[i], k, v), consequence_of_gold=T.consequence(probs[i], k, int(gold[i, k])),
                      **{x: r.get(x) for x in ('ok', 'sub', 'int', 'int_informative', 'trans', 'trans_hosts', 'trans_separated', '_hits', '_n')}))
    return r
for i, k in wrong:
    print('source stage', out['src'][i][k]); show(i, k, int(acc[i, k]), 'ACCEPTED'); show(i, k, int(gold[i, k]), 'GOLD    ')
    ok_vals = [v for v in range(M.P) if ver.check_batch(probs, pre, y0, [(i, k, v)], NEW)[0]['ok']]
    print('all values the verifier accepts here:', ok_vals)
miss = []
for i in correct.nonzero().flatten().tolist():
    r = random.Random(SEED + 1000 + i)
    for k in range(3):
        g = int(gold[i, k]); r.choice([1]) if False else None
        ob = (g + r.choice([1, -1])) % M.P; r.choice([v for v in range(M.P) if v != g])
        if ver.check_batch(probs, pre, y0, [(i, k, ob)], NEW)[0]['ok']: miss.append((i, k, ob))
print('off-by-one glosses accepted', miss)
for i, k, v in miss: show(i, k, v, 'OFF-BY-1'); show(i, k, int(gold[i, k]), 'GOLD    ')
have = ver.have
print('values without a prototype, per latent:', {k + 1: [v for v in range(M.P) if not bool(have[k, v])] for k in range(3)})
from verify_trans import choose_hosts
for i, k in wrong:
    for v in (int(acc[i, k]), int(gold[i, k])):
        h, sep = choose_hosts(i, k, v, have[k].numpy().astype(bool)); print('hosts for', v, h, 'separated', sep)
