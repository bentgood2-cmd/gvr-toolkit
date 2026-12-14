"""Amendment 3: vocabulary growth for concepts outside the grammar.
Blind: uses only input tokens, latents and the model's own answers.

grow():
  1. grammar discovery (Amendment 2, unchanged) over leaves a,b,c,d.
  2. for each unexplained latent: readout-first naming -> dependency set S -> new primitive t = Table(S).
  3. add primitives as grammar leaves, re-run grammar discovery on unexplained latents; repeat until no progress.
"""
import numpy as np, torch, random, itertools, sys
sys.path.insert(0, 'harness')
import discover as D
from model import P, N_STEPS, run_latent
from sklearn.cluster import KMeans
from sklearn.metrics import normalized_mutual_info_score

SEED = 20261214
POS_NAMES = ['a', 'o1', 'b', 'o2', 'c', 'o3', 'd']
NAME_ITEMS, NAME_THRESH = 30, 0.8
TOP_F = 5
DEP_ACC, DEP_SEEN = 0.95, 0.30
MAX_S = 3


class Vocab:
    """Primitive leaves beyond a,b,c,d: each is a learned table over input positions S."""
    def __init__(s):
        s.prims = []                                  # list of dict(S=tuple, table=dict, name=str)

    def n_leaves(s):
        return 4 + len(s.prims)

    def augment(s, X):
        cols = [X]
        for p in s.prims:
            keys = [tuple(int(x) for x in row[list(p['S'])]) for row in X]
            cols.append(np.array([[p['table'].get(k, -1)] for k in keys]))
        return np.concatenate(cols, 1)

    def activate(s):
        """Point discover.ev / show at the augmented columns."""
        D.LEAF_COL = [0, 2, 4, 6] + [7 + j for j in range(len(s.prims))]
        D.NAMES = 'abcd' + ''.join(p['name'] for p in s.prims)


# ---------- generalized grammar (n leaves) ----------
def ev_masked(t, XA):
    """Evaluate t; items where any primitive leaf of t is an unknown table cell get -1 (missing), not a wrapped value."""
    v = D.ev(t, XA).copy()
    for l in D.leaves_of(t) if t != 'z' else ():
        if l >= 4: v[XA[:, D.LEAF_COL[l]] < 0] = -1
    return v


def all_hypotheses(XA, n_leaves):
    seen = {}
    for r in range(1, min(4, n_leaves) + 1):
        for S in itertools.combinations(range(n_leaves), r):
            for perm in itertools.permutations(S):
                for t in D.gen_trees(perm, [0, 1, 2]):
                    v = ev_masked(t, XA)
                    if (v >= 0).mean() < 0.5: continue              # mostly unknown cells: unusable
                    key = v.tobytes()
                    if key not in seen or D.size(t) < D.size(seen[key]): seen[key] = t
    return list(seen.values())


def readouts(E, n_leaves):
    used = D.leaves_of(E) if E is not None else set()
    free_leaves = [l for l in range(n_leaves) if l not in used]
    free_slots = [s for s in range(3) if E is None or s not in D.slots_of(E)]
    out = ['z']
    for r in range(1, len(free_leaves) + 1):
        if r > len(free_slots): break
        for S in itertools.combinations(free_leaves, r):
            for perm in itertools.permutations(('z',) + S):
                out.extend(D.gen_trees(perm, free_slots))
    return list(dict.fromkeys(out))


@torch.no_grad()
def answers_with(model, pre, idx, k, vecs, chunk=4096):
    out = []
    for s in range(0, len(idx), chunk):
        _, a = run_latent(model, pre[idx[s:s + chunk]], override={k: vecs[s:s + chunk]})
        out.append(a.argmax(-1))
    return torch.cat(out).numpy()


def intervention_score_vals(model, XA, pre, lat, y0, k, vals, F, rng, n_items=40):
    """As discover.intervention_score, but with the latent's hypothesised values given directly."""
    proto, have = D.proto_by_value(lat[:, k], vals)
    items = rng.sample([i for i in range(len(XA)) if vals[i] >= 0], n_items)
    idx, vec, want = [], [], []
    for i in items:
        idx.append(i); vec.append(proto[vals[i]]); want.append(int(y0[i]))
        base = int(D.ev(F, XA[i:i + 1], np.array([vals[i]]))[0])
        alts = [v for v in range(P) if v != vals[i] and have[v] and int(D.ev(F, XA[i:i + 1], np.array([v]))[0]) != base]
        for v in rng.sample(alts, min(3, len(alts))):
            idx.append(i); vec.append(proto[v]); want.append(int(D.ev(F, XA[i:i + 1], np.array([v]))[0]))
    got = answers_with(model, pre, torch.tensor(idx), k, torch.stack(vec))
    return float((got == np.array(want)).mean()), len(idx)


def grammar_pass(model, X, pre, lat, y0, voc, ks, log):
    """Amendment-2 discovery restricted to latents ks, over the current vocabulary."""
    voc.activate(); XA = voc.augment(X); y0n = y0.numpy()
    H = all_hypotheses(XA, voc.n_leaves()); Hvals = [ev_masked(t, XA) for t in H]
    log(f'grammar pass over leaves {D.NAMES}: {len(H)} distinct hypotheses')
    res = {}
    for k in ks:
        km = KMeans(n_clusters=D.NC, n_init=4, random_state=SEED).fit(lat[:, k].numpy())
        nmi = np.array([normalized_mutual_info_score(km.labels_[v >= 0], v[v >= 0]) for v in Hvals])   # known items only
        best = None
        for h in np.argsort(-nmi)[:D.TOP_E]:
            E = H[h]; ve = Hvals[h]
            kn = ve >= 0
            Fs = sorted([F for F in readouts(E, voc.n_leaves()) if (D.ev(F, XA, ve)[kn] == y0n[kn]).mean() >= 0.99], key=D.size)[:5]
            for F in Fs:
                s_, n_ = intervention_score_vals(model, XA, pre, lat, y0, k, ve, F, random.Random(SEED + 17 * k + int(h)))
                log(f'  latent {k+1}: E={D.show(E):24s} NMI={nmi[h]:.3f} F={D.show(F):22s} intervention={s_:.3f}')
                if s_ >= D.ACCEPT and (best is None or s_ > best['intervention']):
                    best = dict(E=D.show(E), F=D.show(F), _E=E, _F=F, nmi=round(float(nmi[h]), 4), intervention=round(s_, 4), trials=n_)
        res[k] = best
        log(f'latent {k+1} -> ' + (f"E={best['E']}, F={best['F']}" if best else 'UNEXPLAINED'))
    return res


def name_by_readout(model, X, XA, pre, lat, y0, k, voc, log):
    """Readout-first: cluster latents; rank readouts F by observational cluster consistency; name centroids by intervention."""
    y0n = y0.numpy()
    km = KMeans(n_clusters=D.NC, n_init=4, random_state=SEED).fit(lat[:, k].numpy())
    lab = km.labels_; cents = torch.tensor(km.cluster_centers_, dtype=lat.dtype)
    scored = []
    for F in readouts(None, voc.n_leaves()):
        if F == 'z' and False: continue
        M = np.stack([D.ev(F, XA, np.full(len(XA), v)) == y0n for v in range(P)], 1)   # (N, P)
        tot = 0
        for c in range(D.NC):
            m = lab == c
            if m.any(): tot += M[m].sum(0).max()
        scored.append((tot / len(XA), F))
    scored.sort(key=lambda x: -x[0])
    log(f'  latent {k+1}: {len(scored)} readouts; top observational: ' +
        ', '.join(f'{D.show(F)}={s:.3f}' for s, F in scored[:TOP_F]))
    rng = random.Random(SEED + 99 + k)
    sample = rng.sample(range(len(XA)), NAME_ITEMS)
    best = None
    for obs, F in scored[:TOP_F]:
        idx = torch.tensor([i for _ in range(D.NC) for i in sample])
        got = answers_with(model, pre, idx, k, cents.repeat_interleave(NAME_ITEMS, 0)).reshape(D.NC, NAME_ITEMS)
        imp = np.stack([np.stack([D.ev(F, XA[sample], np.full(NAME_ITEMS, v)) for v in range(P)], 0)], 0)[0]  # (P, items)
        names = []
        for c in range(D.NC):
            fr = (imp == got[c][None]).mean(1)
            names.append(int(fr.argmax()) if fr.max() >= NAME_THRESH else -1)
        vals = np.array([names[l] for l in lab])
        named_frac = float((vals >= 0).mean())
        if named_frac < 0.9:
            log(f'    F={D.show(F)}: only {named_frac:.2f} of items in named clusters'); continue
        s_, n_ = intervention_score_vals(model, XA, pre, lat, y0, k, vals, F, random.Random(SEED + 7 + k))
        log(f'    F={D.show(F)}: named {sum(n >= 0 for n in names)}/{D.NC} clusters, items {named_frac:.3f}, intervention={s_:.3f}')
        if s_ >= D.ACCEPT and (best is None or s_ > best[0]):
            best = (s_, F, vals)
    return best


def dependency(XA_inputs, vals, log, k):
    """Smallest set of input positions S such that vals is a cross-validated deterministic function of S."""
    N = len(vals); rng = np.random.RandomState(SEED + k); half = rng.rand(N) < 0.5
    ok_items = vals >= 0
    for size in range(1, MAX_S + 1):
        results = []
        for S in itertools.combinations(range(7), size):
            keys = [tuple(int(x) for x in row[list(S)]) for row in XA_inputs]
            accs, seens = [], []
            for A, B in [(half, ~half), (~half, half)]:
                tab = {}
                for i in np.where(A & ok_items)[0]: tab.setdefault(keys[i], []).append(vals[i])
                tab = {kk: max(set(v), key=v.count) for kk, v in tab.items()}
                Bi = np.where(B & ok_items)[0]; seen = [i for i in Bi if keys[i] in tab]
                seens.append(len(seen) / max(1, len(Bi)))
                accs.append(np.mean([tab[keys[i]] == vals[i] for i in seen]) if seen else 0.0)
            results.append((np.mean(accs), np.mean(seens), S))
        passing = [r for r in results if r[0] >= DEP_ACC and r[1] >= DEP_SEEN]
        top = sorted(results, key=lambda r: -r[0])[:3]
        log(f'  dependency size {size}: best ' + ', '.join(f"{{{','.join(POS_NAMES[j] for j in S)}}} acc={a:.3f} seen={sn:.2f}" for a, sn, S in top))
        if passing:
            return max(passing, key=lambda r: (r[0], r[1]))
    return None


def grow(model, probs, pre, lat, y0, log=print, max_rounds=3):
    X = np.array(probs)
    voc = Vocab()
    report = dict(rounds=[])
    chosen = grammar_pass(model, X, pre, lat, y0, voc, list(range(N_STEPS)), log)
    report['grammar_only'] = {k + 1: (None if v is None else dict(E=v['E'], F=v['F'])) for k, v in chosen.items()}
    for rnd in range(max_rounds):
        todo = [k for k in range(N_STEPS) if chosen[k] is None]
        if not todo: break
        new = False
        for k in todo:
            voc.activate(); XA = voc.augment(X)
            log(f'round {rnd+1}: latent {k+1} unexplained -> readout-first naming')
            b = name_by_readout(model, X, XA, pre, lat, y0, k, voc, log)
            if b is None: log(f'  latent {k+1}: no verified readout'); continue
            s_, F, vals = b
            dep = dependency(X, vals, log, k)
            if dep is None: log(f'  latent {k+1}: no small dependency set; stays unexplained'); continue
            acc, seen, S = dep
            tab = {}
            for i in range(len(X)):
                if vals[i] >= 0: tab.setdefault(tuple(int(x) for x in X[i, list(S)]), []).append(int(vals[i]))
            tab = {kk: max(set(v), key=v.count) for kk, v in tab.items()}
            if any(p['S'] == S and p['table'] == tab for p in voc.prims):
                log(f'  latent {k+1}: concept equals existing primitive but grammar still fails; stays unexplained'); continue
            name = 'tuvwxyz'[len(voc.prims)]
            voc.prims.append(dict(S=S, table=tab, name=name, from_latent=k + 1, readout=D.show(F), dep_acc=round(float(acc), 4), dep_seen=round(float(seen), 4)))
            log(f'  NEW PRIMITIVE {name} = Table({",".join(POS_NAMES[j] for j in S)}) [{len(tab)} cells, cv acc {acc:.3f}, seen {seen:.2f}] from latent {k+1}')
            new = True
            break                                           # grow one primitive at a time, then re-run grammar
        if not new: break
        again = grammar_pass(model, X, pre, lat, y0, voc, todo, log)
        for k in todo: chosen[k] = again[k]
        report['rounds'].append({k + 1: (None if chosen[k] is None else dict(E=chosen[k]['E'], F=chosen[k]['F'])) for k in todo})
    voc.activate()
    return chosen, voc, report


def make_consequence(chosen, voc):
    def conseq(prob, k, v):
        c = chosen[k]
        if c is None: return -1
        voc.activate()
        XA = voc.augment(np.array([prob]))
        return int(D.ev(c['_F'], XA, np.array([v]))[0])
    return conseq
