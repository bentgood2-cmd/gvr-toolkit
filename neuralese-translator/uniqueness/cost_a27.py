"""Development measurement: on items the A5/A6 translator accepted, how many have another value that also passes (would abstain
under the uniqueness rule), and how many fault items change verdict. usage: cost_a27.py TAG MODEL SPLIT"""
import torch, json, sys, random, pickle, time
ND = '/home/claude/gvr-toolkit/neuralese-translator'
sys.path.insert(0, f'{ND}/harness'); sys.path.insert(1, '/home/claude/a27')
import model as M, translator as T, grow3 as G3, verify_trans as VT, verify_unique as VU
from task_table3 import chain_table3; from task_table2 import chain_table2; from task_tree import chain_tree; from task_table import chain_table
T.Verifier = VT.VerifierT                                           # as score6 line 14
torch.set_num_threads(2); torch.manual_seed(0)
TAG, MODEL, SPLIT, TASK = sys.argv[1:5]
gold_fn = {'chain': M.chain, 'tree': chain_tree, 'table': chain_table, 'table2': chain_table2, 'table3': chain_table3}[TASK]
model = M.GPT(); model.load_state_dict(torch.load(f'{ND}/{MODEL}')); model.eval()
probs = [tuple(p) for p in json.load(open(f'{ND}/data/{SPLIT}.json'))]; gold = torch.tensor([gold_fn(p) for p in probs])
st = pickle.load(open(f'{ND}/results/a6_dev_state_{TAG}.pkl', 'rb')); chosen, voc, symmap, specs = st['chosen'], st['voc'], st['symmap'], st['specs']
pre, lat, y0 = T.encode(model, probs)
dev_probs = [tuple(p) for p in json.load(open(f'{ND}/data/dev.json'))]; dev_pre, _, _ = T.encode(model, dev_probs)
VT.CTX.update(lat=lat, host_probs=dev_probs, host_pre=dev_pre, same_split=(SPLIT == 'dev'))   # as score6 line 49
voc.activate(); T.consequence = G3.make_consequence(chosen, voc, specs)                     # as score6 line 86
t0 = time.time()
out = T.translate(model, probs, st['translator']['new'] if SPLIT != 'dev' else None, use=('sub', 'int', 'trans'))
acc = out['accepted']; correct = (y0 == gold[:, 2])
items = [(i, k, int(acc[i, k])) for i in correct.nonzero().flatten().tolist() for k in range(M.N_STEPS) if acc[i, k] >= 0]
U = VU.VerifierU(model, out['ver'].proto, out['ver'].have)
res = U.check_batch(probs, pre, y0, items, ('sub', 'int', 'trans'))
def true_val(i, k, v):
    return symmap[k].get(v, -2) if k in symmap else v
abst = [(it, r.get('rivals')) for it, r in zip(items, res) if not r['ok']]
wrong_before = sum(true_val(i, k, v) != int(gold[i, k]) for i, k, v in items)
wrong_after = sum(true_val(i, k, v) != int(gold[i, k]) for (i, k, v), r in zip(items, res) if r['ok'])
print(json.dumps(dict(tag=TAG, split=SPLIT, accepted=len(items), wrong_before=wrong_before, wrong_after=wrong_after,
                      would_abstain=len(abst), abstain_examples=[[list(a[0]), a[1]] for a in abst[:8]], seconds=round(time.time() - t0))))
