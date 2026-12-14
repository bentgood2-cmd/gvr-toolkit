import json, random, sys
sys.path.insert(0, 'harness'); from model import sample_problem
seen = set(tuple(p) for f in ['data/dev.json', 'data/heldout.json', 'data/heldout2.json', 'data/heldout3.json'] for p in json.load(open(f)))
rng = random.Random(20261217)   # published seed, amendment 3
h4 = []
while len(h4) < 1500:
    p = sample_problem(rng)
    if p not in seen: seen.add(p); h4.append(p)
json.dump(h4, open('data/heldout4.json', 'w')); print(len(h4))
