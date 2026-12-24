import json, random, sys
sys.path.insert(0, 'harness'); from model import sample_problem
seen = set(tuple(p) for f in ['data/dev.json'] + [f'data/heldout{s}.json' for s in ['', '2', '3', '4', '5', '6', '7', '8']] for p in json.load(open(f)))
rng = random.Random(20270109)   # published seed, amendment 27
h = []
while len(h) < 1500:
    p = sample_problem(rng)
    if p not in seen: seen.add(p); h.append(p)
json.dump(h, open('data/heldout9.json', 'w')); print(len(h))
