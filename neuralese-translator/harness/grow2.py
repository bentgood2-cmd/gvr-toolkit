"""Amendment 4: interchange readouts for concepts that are arbitrary AND used arbitrarily.
Blind: inputs, latents and the model's own answers only.

grow2():
  1. Amendment-3 grow() unchanged.
  2. Numeric naming (readout-first) for every still-unexplained latent that has an arithmetic readout.
  3. A latent k with no arithmetic readout is read through the next named latent j: substitute each cluster centroid of k,
     map the resulting latent j to its named value w, learn w = row_c(x_S') per cluster, merge clusters with equal rows into symbols.
  4. Symbol depends on inputs S -> symbolic primitive t; numeric primitive u = G(t, x_S'); grammar re-run with u as a leaf.
"""
import numpy as np, torch, random, itertools, sys
sys.path.insert(0, 'harness')
import discover as D
import grow as G
from model import P, N_STEPS, run_latent
from sklearn.cluster import KMeans

SEED = 20261214
INTER_ITEMS = 80
MERGE_AGREE, MERGE_MIN_SHARED = 0.95, 8
MIN_SUPPORT = 15          # clusters with fewer dev items get no symbol (too little evidence)


class Vocab2(G.Vocab):
    """Adds composed numeric primitives u = G(sym(S), x_S'), and symbolic primitives kept out of the arithmetic grammar."""
    def __init__(s):
        super().__init__(); s.symbolic = []

    def sym_of(s, sp, X):
        return np.array([sp['table'].get(tuple(int(x) for x in row[list(sp['S'])]), -1) for row in X])

    def augment(s, X):
        cols = [X]
        for p in s.prims:
            if p.get('kind') == 'compose':
                sym = s.sym_of(s.symbolic[p['base']], X)
                vals = [p['G'].get(int(sy), {}).get(tuple(int(x) for x in row[list(p['S2'])]), -1) if sy >= 0 else -1
                        for sy, row in zip(sym, X)]
                cols.append(np.array(vals)[:, None])
            else:
                keys = [tuple(int(x) for x in row[list(p['S'])]) for row in X]
                cols.append(np.array([[p['table'].get(k, -1)] for k in keys]))
        return np.concatenate(cols, 1)


@torch.no_grad()
def latents_with(model, pre, idx, k, vecs, j, chunk=4096):
    out = []
    for s_ in range(0, len(idx), chunk):
        lats, _ = run_latent(model, pre[idx[s_:s_ + chunk]], override={k: vecs[s_:s_ + chunk]})
        out.append(lats[j])
    return torch.cat(out)


def numeric_names(model, X, pre, lat, y0, chosen, voc, log):
    """Per latent: numeric value per dev item, from the chosen grammar E, else readout-first naming. None if neither."""
    voc.activate(); XA = voc.augment(X)
    names = {}
    for k in range(N_STEPS):
        if chosen[k] is not None:
            names[k] = dict(vals=G.ev_masked(chosen[k]['_E'], XA), F=chosen[k]['_F'], how='grammar')
            continue
        b = G.name_by_readout(model, X, XA, pre, lat, y0, k, voc, log)
        names[k] = None if b is None else dict(vals=b[2], F=b[1], how='readout')
        log(f'  latent {k+1}: numeric naming ' + ('failed' if b is None else f'via readout {D.show(b[1])}'))
    return names


def nearest_value(vecs, proto, have):
    idx = np.where(have)[0]
    d = torch.cdist(vecs, proto[idx])
    return idx[d.argmin(1).numpy()]


def interchange_symbols(model, X, pre, lat, k, j, jnames, log):
    """Read latent k through latent j. Returns symbols per dev item, readout rows, S', merge info."""
    km = KMeans(n_clusters=D.NC, n_init=4, random_state=SEED).fit(lat[:, k].numpy())
    cents = torch.tensor(km.cluster_centers_, dtype=lat.dtype); lab = km.labels_
    jproto, jhave = D.proto_by_value(lat[:, j], jnames['vals'])
    rng = random.Random(SEED + 300 + k)
    items = rng.sample(range(len(X)), INTER_ITEMS)
    idx = torch.tensor([i for _ in range(D.NC) for i in items])
    lj = latents_with(model, pre, idx, k, cents.repeat_interleave(INTER_ITEMS, 0), j)
    w = nearest_value(lj, jproto, jhave).reshape(D.NC, INTER_ITEMS)
    Xi = X[items]
    # smallest S' such that w is a function of (cluster, x_S'), split-half cross-validated
    half = np.random.RandomState(SEED + k).rand(INTER_ITEMS) < 0.5
    best = None
    for size in (1, 2):
        for S2 in itertools.combinations(range(7), size):
            keys = [tuple(int(x) for x in row[list(S2)]) for row in Xi]
            accs, seens = [], []
            for A, B in [(half, ~half), (~half, half)]:
                hit = tot = seen = 0
                for c in range(D.NC):
                    tab = {}
                    for t in np.where(A)[0]: tab.setdefault(keys[t], []).append(int(w[c, t]))
                    tab = {kk: max(set(v), key=v.count) for kk, v in tab.items()}
                    for t in np.where(B)[0]:
                        tot += 1
                        if keys[t] in tab: seen += 1; hit += tab[keys[t]] == w[c, t]
                accs.append(hit / max(1, seen)); seens.append(seen / max(1, tot))
            r = (float(np.mean(accs)), float(np.mean(seens)), S2)
            if r[0] >= 0.95 and r[1] >= 0.3 and (best is None or r[0] > best[0]): best = r
        if best: break
    if best is None:
        log(f'  latent {k+1}: no small S\' makes latent {j+1} a function of (cluster, S\')'); return None
    acc, seen, S2 = best
    log(f'  latent {k+1} read through latent {j+1}: w = row_cluster(' + ','.join(G.POS_NAMES[q] for q in S2) + f') cv acc {acc:.3f}, seen {seen:.2f}')
    keys = [tuple(int(x) for x in row[list(S2)]) for row in Xi]
    rows = []
    for c in range(D.NC):
        tab = {}
        for t in range(INTER_ITEMS): tab.setdefault(keys[t], []).append(int(w[c, t]))
        rows.append({kk: max(set(v), key=v.count) for kk, v in tab.items()})
    # merge clusters with the same readout row (union-find)
    big = [c for c in range(D.NC) if (lab == c).sum() >= MIN_SUPPORT]
    if len(big) < D.NC:
        log(f'  latent {k+1}: {D.NC - len(big)} clusters below {MIN_SUPPORT} items left without a symbol '
            f'({int(sum((lab == c).sum() for c in range(D.NC) if c not in big))} items unexplained)')
    parent = list(range(D.NC))
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for c1, c2 in itertools.combinations(big, 2):
        sh = set(rows[c1]) & set(rows[c2])
        if len(sh) >= MERGE_MIN_SHARED and np.mean([rows[c1][q] == rows[c2][q] for q in sh]) >= MERGE_AGREE:
            parent[find(c1)] = find(c2)
    roots = sorted(set(find(c) for c in big))
    sym_of_cluster = {c: (roots.index(find(c)) if c in big else -1) for c in range(D.NC)}
    if len(roots) > P:
        log(f'  latent {k+1}: {len(roots)} symbols exceed the {P} the translator can represent; stays unexplained'); return None
    Gtab = {}
    for c in big:
        for kk, v in rows[c].items(): Gtab.setdefault(sym_of_cluster[c], {}).setdefault(kk, []).append(v)
    Gtab = {s_: {kk: max(set(v), key=v.count) for kk, v in d.items()} for s_, d in Gtab.items()}
    syms = np.array([sym_of_cluster[l] for l in lab])
    log(f'  latent {k+1}: {len(big)} supported clusters merged into {len(roots)} symbols')
    return dict(syms=syms, G=Gtab, S2=S2, m=len(roots), cents=cents, sym_of_cluster=sym_of_cluster, cv_acc=acc, rows=rows, labels=lab)


def grow2(model, probs, pre, lat, y0, log=print):
    X = np.array(probs)
    chosen, voc3, rep3 = G.grow(model, probs, pre, lat, y0, log=log)
    voc = Vocab2(); voc.prims = voc3.prims
    report = dict(a3=dict(grammar_only=rep3['grammar_only'], rounds=rep3['rounds'],
                          final={k + 1: (None if chosen[k] is None else dict(E=chosen[k]['E'], F=chosen[k]['F'])) for k in range(N_STEPS)}),
                  interchange=None)
    if all(c is not None for c in chosen.values()):
        return chosen, voc, report
    log('A4: numeric naming of unexplained latents')
    names = numeric_names(model, X, pre, lat, y0, chosen, voc, log)
    for k in range(N_STEPS):
        if chosen[k] is not None or names[k] is not None: continue
        js = [j for j in range(k + 1, N_STEPS) if names[j] is not None]
        if not js: log(f'  latent {k+1}: no named downstream latent'); continue
        j = js[0]
        r = interchange_symbols(model, X, pre, lat, k, j, names[j], log)
        if r is None: continue
        dep = G.dependency(X, r['syms'], log, k)
        if dep is None: log(f'  latent {k+1}: symbol has no small input dependency'); continue
        S = dep[2]
        tab = {}
        for i in range(len(X)): tab.setdefault(tuple(int(x) for x in X[i, list(S)]), []).append(int(r['syms'][i]))
        tab = {kk: max(set(v), key=v.count) for kk, v in tab.items()}
        voc.symbolic.append(dict(S=S, table=tab, name='s', latent=k + 1, m=r['m']))
        uname = 'tuvwxyz'[len(voc.prims)]
        voc.prims.append(dict(kind='compose', base=len(voc.symbolic) - 1, S2=r['S2'], G=r['G'], name=uname,
                              S=tuple(sorted(set(S) | set(r['S2']))), table={}, from_latent=k + 1, readout=f'via latent {j+1}',
                              dep_acc=round(float(dep[0]), 4), dep_seen=round(float(dep[1]), 4)))
        log(f'  NEW SYMBOLIC PRIMITIVE s = Table({",".join(G.POS_NAMES[q] for q in S)}) with {r["m"]} symbols; '
            f'NEW PRIMITIVE {uname} = G(s, {",".join(G.POS_NAMES[q] for q in r["S2"])})')
        report['interchange'] = dict(latent=k + 1, through=j + 1, S=[G.POS_NAMES[q] for q in S], S2=[G.POS_NAMES[q] for q in r['S2']],
                                     m=r['m'], cv_acc=round(r['cv_acc'], 4), dep_acc=round(float(dep[0]), 4))
        # re-run grammar on the other unexplained latents with the new numeric primitive
        todo = [q for q in range(N_STEPS) if chosen[q] is None and q != k]
        again = G.grammar_pass(model, X, pre, lat, y0, voc, todo, log)
        for q in todo: chosen[q] = again[q]
        # readout of latent k: F_j(G(z, x_S'), x), verified by intervention
        if chosen[j] is None: log(f'  latent {j+1} still unexplained; cannot build readout for latent {k+1}'); continue
        spec = dict(Fj=chosen[j]['_F'], S2=r['S2'], G=r['G'])
        readout = lambda prob, z: custom_readout(spec, voc, prob, z)
        syms = r['syms']; proto, have = D.proto_by_value(lat[:, k], syms)
        rng = random.Random(SEED + 500 + k); idx, vec, want = [], [], []
        for i in rng.sample([q for q in range(len(X)) if syms[q] >= 0], 40):
            base = readout(tuple(X[i]), syms[i])
            idx.append(i); vec.append(proto[syms[i]]); want.append(int(y0[i]))
            alts = [v for v in range(P) if v != syms[i] and have[v] and readout(tuple(X[i]), v) not in (-1, base)]
            for v in rng.sample(alts, min(3, len(alts))):
                idx.append(i); vec.append(proto[v]); want.append(readout(tuple(X[i]), v))
        got = G.answers_with(model, pre, torch.tensor(idx), k, torch.stack(vec))
        score = float((got == np.array(want)).mean())
        log(f'  latent {k+1}: symbolic readout intervention={score:.3f} ({len(idx)} trials)')
        if score >= D.ACCEPT:
            chosen[k] = dict(E=f'symbol of Table({",".join(G.POS_NAMES[q] for q in S)})',
                             F=f'{chosen[j]["F"]} with z := G(z, {",".join(G.POS_NAMES[q] for q in r["S2"])})',
                             _E=None, _F=None, custom=spec, nmi=None, intervention=round(score, 4), trials=len(idx), syms=syms)
    voc.activate()
    return chosen, voc, report


def custom_readout(spec, voc, prob, z):
    """Readout of a symbolic latent: F_j(G(z, x_S'), x)."""
    g = spec['G'].get(int(z), {}).get(tuple(int(prob[q]) for q in spec['S2']), -1)
    if g < 0: return -1
    voc.activate()
    return int(D.ev(spec['Fj'], voc.augment(np.array([prob])), np.array([g]))[0])


def make_consequence(chosen, voc):
    def conseq(prob, k, v):
        c = chosen[k]
        if c is None: return -1
        if c.get('custom'): return custom_readout(c['custom'], voc, prob, v)
        voc.activate()
        return int(D.ev(c['_F'], voc.augment(np.array([prob])), np.array([v]))[0])
    return conseq
