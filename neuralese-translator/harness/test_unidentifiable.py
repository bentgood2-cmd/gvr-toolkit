"""Regression test: a wrong gloss on an item whose downstream ignores the step value must be rejected."""
import sys, torch, importlib.util
sys.path.insert(0, 'harness')
from model import *
path = sys.argv[1] if len(sys.argv) > 1 else 'harness/translator.py'
spec = importlib.util.spec_from_file_location('tr', path); tr = importlib.util.module_from_spec(spec); spec.loader.exec_module(tr)
model = GPT(); model.load_state_dict(torch.load('results/model.pt')); model.eval()
import random
r = random.Random(3); probs = [sample_problem(r) for _ in range(400)]
prob = (5, 0, 7, 2, 0, 0, 3)            # ((5+7)*0)+3 : step-1 value has no effect on the answer
probs.append(prob)
pre, lat, y0 = tr.encode(model, probs)
proto, have = tr.build_prototypes(lat, tr.lens(model, lat).argmax(-1))
ver = tr.Verifier(model, proto, have)
i = len(probs) - 1; g = chain(prob)[0]; wrong = (g + 5) % P
res = ver.check_batch(probs, pre, y0, [(i, 0, wrong)], ('sub', 'int'))[0]
print('wrong gloss accepted on unidentifiable item:', res['ok'])
sys.exit(1 if res['ok'] else 0)
