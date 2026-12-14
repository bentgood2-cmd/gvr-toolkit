"""Amendment 6: recursive interchange for chains of arbitrary steps.
Blind: inputs, latents and the model's own answers only.

grow3():
  0. Amendment-4 grow2() unchanged (its result is reported, then used as the starting point).
  1. Backward pass: for k = last..first, a latent with no verified readout is read through latent k+1, whether k+1 is named by number or
     by symbol. Readout(k) = Readout(k+1) composed with the learned table G_k(z, x_S').
  2. Forward pass: each latent's named value is described as a table over the smallest set of input positions plus earlier symbols.
  3. Every readout is verified by intervention before it is accepted.
"""
import numpy as np, torch, random, itertools, sys
sys.path.insert(0, 'harness')
import discover as D
import grow as G
import grow2 as G2
from model import P, N_STEPS

SEED = 20261214


def readout(specs, voc, k, prob, z):
    """Implied answer if latent k held z. specs[k]: {'type': 'grammar', 'F': tree} or {'type': 'table', 'next': j, 'S2': S', 'G': {z: {key: w}}}."""
    sp = specs.get(k)
    if sp is None or z < 0: return -1
    if sp['type'] == 'grammar':
        voc.activate()
        return int(D.ev(sp['F'], voc.augment(np.array([prob])), np.array([z]))[0])
    w = sp['G'].get(int(z), {}).get(tuple(int(prob[q]) for q in sp['S2']), -1)
    return readout(specs, voc, sp['next'], prob, w)


def dependency_cols(cols, names, vals, log, k, max_s=3):
    """Smallest set of columns such that vals is a split-half cross-validated function of them."""
    N = len(vals); half = np.random.RandomState(SEED + k).rand(N) < 0.5; ok = vals >= 0
    for size in range(1, max_s + 1):
        res = []
        for S in itertools.combinations(range(cols.shape[1]), size):
            keys = [tuple(int(x) for x in row[list(S)]) for row in cols]
            if any(cols[i, list(S)].min() < 0 for i in range(0, N, 97)) and False: pass
            accs, seens = [], []
            for A, B in [(half, ~half), (~half, half)]:
                tab = {}
                for i in np.where(A & ok)[0]:
                    if min(keys[i]) < 0: continue
                    tab.setdefault(keys[i], []).append(vals[i])
                tab = {kk: max(set(v), key=v.count) for kk, v in tab.items()}
                Bi = [i for i in np.where(B & ok)[0] if min(keys[i]) >= 0]
                seen = [i for i in Bi if keys[i] in tab]
                seens.append(len(seen) / max(1, len(Bi))); accs.append(np.mean([tab[keys[i]] == vals[i] for i in seen]) if seen else 0.0)
            res.append((float(np.mean(accs)), float(np.mean(seens)), S))
        top = sorted(res, key=lambda r: -r[0])[:3]
        log(f'  latent {k+1} dependency size {size}: ' + ', '.join(f"{{{','.join(names[j] for j in S)}}} acc={a:.3f} seen={sn:.2f}" for a, sn, S in top))
        passing = [r for r in res if r[0] >= 0.95 and r[1] >= 0.30]
        if passing: return max(passing, key=lambda r: (r[0], r[1]))
    return None


def grow3(model, probs, pre, lat, y0, log=print):
    X = np.array(probs)
    chosen, voc, rep4 = G2.grow2(model, probs, pre, lat, y0, log=log)
    report = dict(a4_final={k + 1: (None if chosen[k] is None else chosen[k]['E']) for k in range(N_STEPS)}, recursive=None)
    if all(c is not None for c in chosen.values()):
        return chosen, voc, report, {}
    log('A6: recursive interchange')
    names = G2.numeric_names(model, X, pre, lat, y0, chosen, voc, log)
    specs = {}
    for k in range(N_STEPS):
        if chosen[k] is not None and chosen[k].get('custom'):
            specs[k] = dict(type='table', next=None, **chosen[k]['custom'])      # A4 symbolic readout (rare here)
        elif names[k] is not None:
            specs[k] = dict(type='grammar', F=names[k]['F'])
    sym = {}
    # 1. backward pass
    for k in reversed(range(N_STEPS)):
        if k in specs or k + 1 >= N_STEPS or (k + 1) not in specs: continue
        j = k + 1
        jn = dict(vals=sym[j]['syms']) if j in sym else names[j]
        r = G2.interchange_symbols(model, X, pre, lat, k, j, jn, log)
        if r is None: continue
        sym[k] = r
        specs[k] = dict(type='table', next=j, S2=r['S2'], G=r['G'])
    # 2. forward pass: describe each latent; 3. verify readouts by intervention
    cols, colnames = X.copy(), list(G.POS_NAMES)
    out = {}
    for k in range(N_STEPS):
        if chosen[k] is not None and not chosen[k].get('custom'):
            out[k] = chosen[k]; continue
        if k not in specs: out[k] = None; log(f'latent {k+1} -> UNEXPLAINED (no readout)'); continue
        vals = sym[k]['syms'] if k in sym else names[k]['vals']
        dep = dependency_cols(cols, colnames, vals, log, k)
        desc = None
        if dep is not None:
            S = dep[2]; desc = ('symbol of ' if k in sym else '') + 'Table(' + ','.join(colnames[q] for q in S) + ')'
        proto, have = D.proto_by_value(lat[:, k], vals)
        rng = random.Random(SEED + 900 + k); idx, vec, want = [], [], []
        for i in rng.sample([q for q in range(len(X)) if vals[q] >= 0], 40):
            base = readout(specs, voc, k, tuple(X[i]), int(vals[i]))
            idx.append(i); vec.append(proto[vals[i]]); want.append(int(y0[i]))
            alts = [v for v in range(P) if v != vals[i] and have[v] and readout(specs, voc, k, tuple(X[i]), v) not in (-1, base)]
            for v in rng.sample(alts, min(3, len(alts))):
                idx.append(i); vec.append(proto[v]); want.append(readout(specs, voc, k, tuple(X[i]), v))
        got = G.answers_with(model, pre, torch.tensor(idx), k, torch.stack(vec))
        score = float((got == np.array(want)).mean())
        chain_desc = []; q = k
        while specs[q]['type'] == 'table':
            chain_desc.append(f'G{q+1}(z,{",".join(G.POS_NAMES[x] for x in specs[q]["S2"])})'); q = specs[q]['next']
        chain_desc.append(D.show(specs[q]['F']))
        log(f'latent {k+1} -> E={desc}, readout={" -> ".join(chain_desc)}, intervention={score:.3f} ({len(idx)} trials)')
        if score >= D.ACCEPT and desc is not None:
            out[k] = dict(E=desc, F=' -> '.join(chain_desc), _E=None, _F=None, spec=k, symbolic=k in sym,
                          syms=vals if k in sym else None, S=dep[2], dep_acc=round(dep[0], 4), nmi=None, intervention=round(score, 4), trials=len(idx))
        else:
            out[k] = None
        if k in sym:                                           # earlier symbols become candidate inputs for later latents
            cols = np.concatenate([cols, np.array(vals)[:, None]], 1); colnames.append(f's{k+1}')
    report['recursive'] = {k + 1: (None if out[k] is None else dict(E=out[k]['E'], readout=out[k]['F'], intervention=out[k]['intervention'],
                                                                     m=(sym[k]['m'] if k in sym else None),
                                                                     through=(specs[k].get('next', -1) + 1 if specs.get(k, {}).get('type') == 'table' else None),
                                                                     S2=([G.POS_NAMES[x] for x in specs[k]['S2']] if specs.get(k, {}).get('type') == 'table' else None)))
                           for k in range(N_STEPS)}
    voc.activate()
    return out, voc, report, specs


def make_consequence(chosen, voc, specs):
    def conseq(prob, k, v):
        c = chosen[k]
        if c is None: return -1
        if c.get('spec') is not None: return readout(specs, voc, k, prob, v)
        if c.get('custom'): return G2.custom_readout(c['custom'], voc, prob, v)
        voc.activate()
        return int(D.ev(c['_F'], voc.augment(np.array([prob])), np.array([v]))[0])
    return conseq
