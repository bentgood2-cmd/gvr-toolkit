import json, random, sys
sys.path.insert(0, 'harness'); from model import sample_problem
seen = set(tuple(p) for f in ['data/dev.json', 'data/heldout.json', 'data/heldout2.json', 'data/heldout3.json', 'data/heldout4.json'] for p in json.load(open(f)))
rng = random.Random(20261218)   # published seed, amendment 4
h = []
while len(h) < 1500:
    p = sample_problem(rng)
    if p not in seen: seen.add(p); h.append(p)
json.dump(h, open('data/heldout5.json', 'w')); print(len(h))
