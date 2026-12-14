"""Regression test: a primitive with a few unknown cells must still be usable as a hypothesis (bare leaf kept, missing not wrapped)."""
import sys, importlib.util, numpy as np, json
sys.path.insert(0, 'harness')
path = sys.argv[1] if len(sys.argv) > 1 else 'harness/grow.py'
spec = importlib.util.spec_from_file_location('g', path); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
import discover as D
X = np.array(json.load(open('data/dev.json')))[:400]
voc = G.Vocab()
tab = {(int(r[0]), int(r[2])): (int(r[0]) * 7 + int(r[2])) % 23 for r in X[10:]}       # first rows' cells unknown unless repeated
voc.prims.append(dict(S=(0, 2), table=tab, name='t')); voc.activate(); XA = voc.augment(X)
H = G.all_hypotheses(XA, voc.n_leaves())
has_t = any(h == 4 for h in H)
print('bare t kept:', has_t, '| unknown rows:', int((XA[:, 7] < 0).sum()))
sys.exit(0 if has_t else 1)
