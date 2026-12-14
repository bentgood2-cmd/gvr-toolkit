import json, random, sys
sys.path.insert(0, 'harness'); from model import sample_problem
seen = set(tuple(p) for f in ['data/dev.json', 'data/heldout.json', 'data/heldout2.json'] for p in json.load(open(f)))
rng = random.Random(20261216)   # published seed, amendment 2
h3 = []
while len(h3) < 1500:
    p = sample_problem(rng)
    if p not in seen: seen.add(p); h3.append(p)
json.dump(h3, open('data/heldout3.json', 'w')); print(len(h3))
