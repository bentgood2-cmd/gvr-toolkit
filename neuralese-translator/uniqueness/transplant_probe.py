"""Development probe: move one thought into many host problems and count which value it acts as (the transplant test, widened).
usage: transplant_probe.py MODEL TASK STATE SPLIT ITEM LATENT(1-based) V1 V2 [N_HOSTS]"""
import torch, json, sys, pickle, random
ND = '/home/claude/gvr-toolkit/neuralese-translator'
sys.path.insert(0, f'{ND}/harness')
import model as M, translator as T, grow3 as G3, verify_trans as VT
from task_table import chain_table
torch.set_num_threads(2)
MODEL, TASK, STATE, SPLIT, ITEM, K, V1, V2 = sys.argv[1:9]; NH = int(sys.argv[9]) if len(sys.argv) > 9 else 200
ITEM, K, V1, V2 = int(ITEM), int(K) - 1, int(V1), int(V2)
gold_fn = {'chain': M.chain, 'table': chain_table}[TASK]
model = M.GPT(); model.load_state_dict(torch.load(f'{ND}/{MODEL}')); model.eval()
probs = [tuple(p) for p in json.load(open(f'{ND}/data/{SPLIT}.json'))]
dev = [tuple(p) for p in json.load(open(f'{ND}/data/dev.json'))]
st = pickle.load(open(f'{ND}/results/{STATE}', 'rb')); st['voc'].activate()
cons = G3.make_consequence(st['chosen'], st['voc'], st['specs'])
_, lat, _ = T.encode(model, probs); dev_pre, _, _ = T.encode(model, dev)
hosts = [h for h in random.Random(5).sample(range(len(dev)), len(dev)) if cons(dev[h], K, V1) != cons(dev[h], K, V2) and dev[h] != probs[ITEM]][:NH]
got = T.answers_with(model, dev_pre, hosts, [K] * len(hosts), lat[ITEM, K].expand(len(hosts), -1).clone()).tolist()
a1 = sum(g == cons(dev[h], K, V1) for g, h in zip(got, hosts)); a2 = sum(g == cons(dev[h], K, V2) for g, h in zip(got, hosts))
print(json.dumps(dict(problem=probs[ITEM], gold=gold_fn(probs[ITEM]), latent=K + 1, hosts=len(hosts), acts_as={V1: a1, V2: a2}, neither=len(hosts) - a1 - a2)))
