"""Amendment 2: blind vocabulary discovery.
Given only input tokens, the model's latents and the model's own answers (never gold intermediates), find for each latent k
a hypothesis E_k (what the latent holds) and a readout F_k (how the answer depends on it), verified by intervention."""
import numpy as np, torch, random, itertools, sys
sys.path.insert(0, 'harness')
from model import P, N_STEPS, run_latent
from sklearn.cluster import KMeans
from sklearn.metrics import normalized_mutual_info_score

SEED = 20261214
LEAF_COL = [0, 2, 4, 6]; SLOT_COL = [1, 3, 5]
NAMES = 'abcd'
TOP_E = 6
N_INT_ITEMS = 40
ACCEPT = 0.90
NC = 2 * P


# ---------- expression grammar ----------
def gen_trees(leaves, slots):
    """All binary trees using exactly `leaves` (each once) and |leaves|-1 distinct slots drawn from `slots`."""
    leaves = tuple(leaves)
    if len(leaves) == 1:
        yield leaves[0]; return
    n = len(leaves)
    for mask in range(1, (1 << n) - 1):
        L = tuple(leaves[i] for i in range(n) if mask >> i & 1)
        R = tuple(leaves[i] for i in range(n) if not mask >> i & 1)
        for j in slots:
            rest = [s for s in slots if s != j]
            for lslots in itertools.combinations(rest, len(L) - 1):
                rslots = [s for s in rest if s not in lslots]
                for lt in gen_trees(L, list(lslots)):
                    for rt in gen_trees(R, rslots):
                        yield ('op', j, lt, rt)


def leaves_of(t):
    return {t} if not isinstance(t, tuple) else leaves_of(t[2]) | leaves_of(t[3])


def slots_of(t):
    return set() if not isinstance(t, tuple) else {t[1]} | slots_of(t[2]) | slots_of(t[3])


def size(t):
    return 1 if not isinstance(t, tuple) else 1 + size(t[2]) + size(t[3])


def show(t):
    if t == 'z': return 'z'
    if not isinstance(t, tuple): return NAMES[t]
    return f'({show(t[2])} o{t[1]+1} {show(t[3])})'


def ev(t, X, z=None):
    if t == 'z': return z
    if not isinstance(t, tuple): return X[:, LEAF_COL[t]]
    op = X[:, SLOT_COL[t[1]]]; x = ev(t[2], X, z); y = ev(t[3], X, z)
    return np.where(op == 0, (x + y) % P, np.where(op == 1, (x - y) % P, (x * y) % P))


def all_hypotheses(X):
    """Every expression over inputs; merged by extensional equality on X (keep smallest)."""
    seen = {}
    for r in range(1, 5):
        for S in itertools.combinations(range(4), r):
            for perm in itertools.permutations(S):
                if r > 1 and perm != tuple(sorted(perm)) and False: pass
                for t in gen_trees(perm, [0, 1, 2]):
                    key = ev(t, X).tobytes()
                    if key not in seen or size(t) < size(seen[key]): seen[key] = t
    return list(seen.values())


def readouts(E):
    """Readouts F: trees using placeholder z once plus unused inputs, with unused slots."""
    free_leaves = [l for l in range(4) if l not in leaves_of(E)]
    free_slots = [s for s in range(3) if s not in slots_of(E)]
    out = ['z']
    for r in range(1, len(free_leaves) + 1):
        for S in itertools.combinations(free_leaves, r):
            if r > len(free_slots): continue
            for perm in itertools.permutations(('z',) + S):
                out.extend(gen_trees(perm, free_slots))
    return list(dict.fromkeys(out))


# ---------- causal machinery ----------
@torch.no_grad()
def answers_with(model, pre, idx, k, vecs):
    _, a = run_latent(model, pre[idx], override={k: vecs})
    return a.argmax(-1).numpy()


def proto_by_value(latk, vals):
    d = latk.shape[1]; proto = torch.zeros(P, d); have = np.zeros(P, bool)
    for v in range(P):
        m = vals == v
        if m.any(): proto[v] = latk[torch.as_tensor(m)].mean(0); have[v] = True
    return proto, have


def intervention_score(model, X, pre, lat, y0, k, E, F, rng):
    """Fraction of trials where (a) substituting the prototype of the item's own E value leaves the answer unchanged and
    (b) substituting prototypes of informative alternatives v' gives F(v', x)."""
    vals = ev(E, X); proto, have = proto_by_value(lat[:, k], vals)
    items = rng.sample(range(len(X)), N_INT_ITEMS)
    idx, vec, want = [], [], []
    for i in items:
        if have[vals[i]]:
            idx.append(i); vec.append(proto[vals[i]]); want.append(int(y0[i]))
        base = int(ev(F, X[i:i + 1], np.array([vals[i]]))[0])
        alts = [v for v in range(P) if v != vals[i] and have[v]
                and int(ev(F, X[i:i + 1], np.array([v]))[0]) != base]
        for v in rng.sample(alts, min(3, len(alts))):
            idx.append(i); vec.append(proto[v]); want.append(int(ev(F, X[i:i + 1], np.array([v]))[0]))
    if not idx: return 0.0, 0
    got = answers_with(model, pre, torch.tensor(idx), k, torch.stack(vec))
    return float((got == np.array(want)).mean()), len(idx)


def discover(model, probs, pre, lat, y0, log=print):
    X = np.array(probs); y0n = y0.numpy()
    H = all_hypotheses(X)
    log(f'hypothesis space: {len(H)} distinct expressions (after merging extensional duplicates on dev)')
    Hvals = [ev(t, X) for t in H]
    vocab = []
    for k in range(N_STEPS):
        km = KMeans(n_clusters=NC, n_init=4, random_state=SEED).fit(lat[:, k].numpy())
        nmi = np.array([normalized_mutual_info_score(km.labels_, v) for v in Hvals])
        order = np.argsort(-nmi)[:TOP_E]
        cands = []
        for h in order:
            E = H[h]; ve = Hvals[h]
            Fs = [F for F in readouts(E) if (ev(F, X, ve) == y0n).mean() >= 0.99]
            Fs = sorted(Fs, key=size)[:5]
            best = (0.0, None, 0)
            for F in Fs:
                s, n = intervention_score(model, X, pre, lat, y0, k, E, F, random.Random(SEED + 17 * k + int(h)))
                if s > best[0]: best = (s, F, n)
            cands.append(dict(E=show(E), nmi=round(float(nmi[h]), 4), n_readouts=len(Fs),
                              F=show(best[1]) if best[1] is not None else None,
                              intervention=round(best[0], 4), trials=best[2], _E=E, _F=best[1]))
            log(f'  latent {k+1}: E={show(E):22s} NMI={nmi[h]:.3f} readouts={len(Fs)} '
                f'best F={show(best[1]) if best[1] is not None else "-":22s} intervention={best[0]:.3f}')
        ok = [c for c in cands if c['_F'] is not None and c['intervention'] >= ACCEPT]
        chosen = max(ok, key=lambda c: (c['intervention'], c['nmi'])) if ok else None
        vocab.append(dict(k=k, chosen=chosen, candidates=cands))
        log(f'latent {k+1} -> ' + (f"E={chosen['E']}, F={chosen['F']}" if chosen else 'UNEXPLAINED'))
    return vocab


def make_consequence(vocab):
    """Consequence function (prob, k, v) -> implied answer, from discovered readouts. Unexplained latents -> None."""
    def conseq(prob, k, v):
        c = vocab[k]['chosen']
        if c is None: return -1
        return int(ev(c['_F'], np.array([prob]), np.array([v]))[0])
    return conseq
