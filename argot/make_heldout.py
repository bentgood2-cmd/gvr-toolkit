import json, random
from argot_model import sample_problem
R='/home/claude/bentgood2-cmd/gvr-toolkit/neuralese-translator/data/'
import glob; seen={tuple(p) for f in glob.glob(R+'*.json') for p in json.load(open(f))}
r=random.Random(20270215); o=[]
while len(o)<20000:
    p=sample_problem(r)
    if p not in seen: seen.add(p); o.append(p)
json.dump(o,open('results/heldout_r2.json','w'))
