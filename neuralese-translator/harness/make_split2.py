import json, random, sys
sys.path.insert(0, 'harness'); from model import sample_problem
seen = set(tuple(p) for f in ['data/dev.json', 'data/heldout.json'] for p in json.load(open(f)))
rng = random.Random(20261215)   # published seed, amendment 1
h2 = []
while len(h2) < 1500:
    p = sample_problem(rng)
    if p not in seen: seen.add(p); h2.append(p)
json.dump(h2, open('data/heldout2.json', 'w')); print(len(h2))
