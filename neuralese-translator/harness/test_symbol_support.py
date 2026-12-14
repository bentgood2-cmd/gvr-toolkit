"""Regression test: on M5 dev, latent-1 symbols must fit the translator (<= 23) and every symbol must be pure-by-behaviour support >= 15."""
import sys, json, torch, numpy as np, importlib.util
sys.path.insert(0, 'harness')
path = sys.argv[1] if len(sys.argv) > 1 else 'harness/grow2.py'
spec = importlib.util.spec_from_file_location('g2', path); G2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(G2)
import model as M, translator as T, grow as G
model = M.GPT(); model.load_state_dict(torch.load('results/model_table2.pt')); model.eval()
probs = [tuple(p) for p in json.load(open('data/dev.json'))]
pre, lat, y0 = T.encode(model, probs); X = np.array(probs)
voc = G2.Vocab2(); XA = voc.augment(X)
b = G.name_by_readout(model, X, XA, pre, lat, y0, 1, voc, lambda s: None)
r = G2.interchange_symbols(model, X, pre, lat, 0, 1, dict(vals=b[2], F=b[1]), lambda s: None)
ok = r is not None and r['m'] <= M.P and min(np.bincount(r['syms'][r['syms'] >= 0])) >= 15
print('symbols:', None if r is None else r['m'], '| ok:', ok)
sys.exit(0 if ok else 1)
