import json, random, sys
sys.path.insert(0, 'harness'); from model import sample_problem
rng = random.Random(20261214)   # published seed
seen = set(); dev = []; held = []
while len(dev) < 1500:
    p = sample_problem(rng)
    if p not in seen: seen.add(p); dev.append(p)
while len(held) < 1500:
    p = sample_problem(rng)
    if p not in seen: seen.add(p); held.append(p)
json.dump(dev, open('data/dev.json', 'w')); json.dump(held, open('data/heldout.json', 'w'))
print(len(dev), len(held))
