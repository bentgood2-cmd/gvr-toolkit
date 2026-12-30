"""Argot extraction: recover an executable language from a latent reasoner.
Blind: uses only input tokens, the model's latents, and the model's own printed answers.
States   = classes of latents that are interchangeable in behaviour.
Opcodes  = (operator token, operand token) -> learned transition over states.
Nothing here knows the tokens are numbers or that the operators are arithmetic."""
import random, numpy as np, torch
from sklearn.cluster import MiniBatchKMeans
from argot_model import P, N_STEPS, prefix_tokens, sample_problem, run_latent

INSTR = [(o, y) for o in range(3) for y in range(P)]      # the 69 surface instructions
SLOT = {0: (3, 4), 1: (5, 6)}                             # latent k is followed by the instruction at these problem positions
K_OVER, MERGE, ACCEPT = 64, 0.90, 0.95


class Abstain(Exception):
    pass


@torch.no_grad()
def run(model, probs, override=None, bs=2048):
    L, A = [[] for _ in range(N_STEPS)], []
    for i in range(0, len(probs), bs):
        ov = {k: v[i:i + bs] for k, v in override.items()} if override else None
        l, a = run_latent(model, torch.tensor([prefix_tokens(p) for p in probs[i:i + bs]]), override=ov)
        for k in range(N_STEPS): L[k].append(l[k])
        A.append(a.argmax(-1))
    return [torch.cat(x) for x in L], torch.cat(A).numpy()


def nearest(x, protos):
    return torch.cdist(x, protos).argmin(1).numpy()


def majority(v, n):
    c = np.bincount(v[v >= 0], minlength=n)
    return int(c.argmax()), c.max() / max(1, len(v))


def find_states(model, lat, k, rng, n_probe=48):
    """Over-cluster latent k, then merge clusters whose real exemplars cause the same answers under the same probes."""
    km = MiniBatchKMeans(K_OVER, random_state=0, n_init=5, batch_size=2048).fit(lat.numpy())
    C = torch.tensor(km.cluster_centers_, dtype=lat.dtype)
    protos = lat[torch.cdist(C, lat).argmin(1)]            # exemplars, not centroids: always a thought the model really had
    probe = [sample_problem(rng) for _ in range(n_probe)]
    ov = protos.repeat_interleave(n_probe, 0)
    _, a = run(model, probe * K_OVER, {k: ov})
    sig = a.reshape(K_OVER, n_probe)
    cls, reps = -np.ones(K_OVER, int), []
    for c in np.argsort(-np.bincount(km.labels_, minlength=K_OVER)):
        agree = [(sig[r] == sig[c]).mean() for r in reps]
        if agree and max(agree) >= MERGE: cls[c] = int(np.argmax(agree))
        else: cls[c] = len(reps); reps.append(c)
    return dict(protos=protos, cls=cls, n=len(reps), rep=protos[reps])


def assign(st, x):
    return st['cls'][nearest(x, st['protos'])]


def transition(model, st, k, st_next, rng, ctx=7):
    """D[z, i]: next state after writing state z into latent k and letting the model run instruction i. Majority over random contexts."""
    a, b = SLOT[k]; probs = []; ov = []
    for z in range(st['n']):
        for o, y in INSTR:
            for _ in range(ctx):
                p = list(sample_problem(rng)); p[a], p[b] = o, y
                probs.append(tuple(p)); ov.append(z)
    L, _ = run(model, probs, {k: st['rep'][ov]})
    s = assign(st_next, L[k + 1]).reshape(st['n'], len(INSTR), ctx)
    D = np.zeros(s.shape[:2], int); conf = np.zeros(s.shape[:2])
    for z in range(st['n']):
        for i in range(len(INSTR)): D[z, i], conf[z, i] = majority(s[z, i], st_next['n'])
    return D, conf


def align(D0, D1, n):
    """Find state maps p01 (step0->step1 names) and p12 with D1[p01[z], i] = p12[D0[z, i]] for all z, i: 'the same instruction does the
    same thing at both steps'. Returns score of the best map; a low score means the steps speak different languages."""
    best = (-1, None, None); z0 = int(np.argmax([len(set(r)) for r in D0]))
    for w in range(n):
        V = np.zeros((n, n), int)
        np.add.at(V, (D0[z0], D1[w]), 1); p12 = V.argmax(1)
        for _ in range(3):
            p01 = np.array([(D1 == p12[D0[z]][None]).mean(1).argmax() for z in range(n)])
            V = np.zeros((n, n), int); np.add.at(V, (D0, D1[p01]), 1); p12 = V.argmax(1)
        if len(set(p01)) < n or len(set(p12)) < n: continue
        s = (D1[p01] == p12[D0]).mean()
        if s > best[0]: best = (s, p01, p12)
    return best


def extract(model, n=12000, seed=20261229, exclude=(), verbose=True, latents_from=None):
    """latents_from: control only. Cluster another model's thoughts but still ask this model for behaviour."""
    say = print if verbose else (lambda *a: None)
    rng = random.Random(seed); exclude = set(exclude); probs = []
    while len(probs) < n:
        p = sample_problem(rng)
        if p not in exclude: probs.append(p)
    L, ans = run(model, probs)
    if latents_from is not None: L, _ = run(latents_from, probs)
    st = [find_states(model, L[k], k, rng) for k in range(N_STEPS)]
    ns = [s['n'] for s in st]; say('states per step', ns)
    if len(set(ns)) != 1: raise Abstain(f'step alphabets differ in size {ns}: no shared language')
    if ns[0] < 2: raise Abstain('only one state: thoughts carry nothing')
    N = ns[0]
    D0, c0 = transition(model, st[0], 0, st[1], rng); D1, c1 = transition(model, st[1], 1, st[2], rng)
    say('transition confidence', round(c0.mean(), 4), round(c1.mean(), 4))
    score, p01, p12 = align(D0, D1, N); say('cross-step alignment', round(float(score), 4))
    if score < ACCEPT: raise Abstain(f'instructions mean different things at different steps (alignment {score:.3f})')
    # Unified state name = step-2 name. to[k][local] -> unified. Step-1 names reach step-2 names by asserting they are the same state:
    s2 = [assign(st[k], L[k]) for k in range(N_STEPS)]
    out = np.array([majority(ans[s2[2] == z], P)[0] for z in range(N)])          # what each final state prints
    # Names at step 1 and step 2 are linked by p01 (0->1) and p12 (1->2): the same instruction table must hold after renaming.
    to1 = p12; to0 = p12[p01]
    D = -np.ones((N, len(INSTR)), int); conflict = 0
    for z in range(N):
        D[to1[z]] = D1[z]
    for z in range(N):
        conflict += (D[to0[z]] != to1[D0[z]]).sum()
    s = [to0[s2[0]], to1[s2[1]], s2[2]]
    X = np.array(probs); inst0 = X[:, 1] * P + X[:, 2]
    entry = np.zeros(P, int); hit = 0
    for a in range(P):
        m = X[:, 0] == a
        sc = [(D[e][inst0[m]] == s[0][m]).mean() for e in range(N)]
        entry[a] = int(np.argmax(sc)); hit += max(sc) * m.sum()
    entry_ok = hit / len(X); say('entry agreement', round(entry_ok, 4), 'unified-table conflicts', int(conflict))
    # loader: an input triple the model itself turns into state z (typical exemplar)
    loader = {}
    for z in range(N):
        idx = np.where((s[0] == z) & (s[2] >= 0))[0]
        loc = int(np.where(to0 == z)[0][0]); d = ((L[0][idx] - st[0]['rep'][loc]) ** 2).sum(1)
        loader[z] = [tuple(int(v) for v in X[idx[j]][:3]) for j in d.argsort()[:5].tolist()]
    return dict(N=N, D=D, out=out, entry=entry if entry_ok >= ACCEPT else None, entry_ok=float(entry_ok), align=float(score),
                conflict=int(conflict), loader=loader, states=st, to=[to0, to1, np.arange(N)], ns=ns)


def read_state(lang, k, lat):
    return lang['to'][k][assign(lang['states'][k], lat)]


def predict(lang, probs, first=None):
    """Interpreter only (no network). first: state after step 1 when the language has no symbolic entry rule."""
    X = np.array(probs); D = lang['D']
    s = D[lang['entry'][X[:, 0]], X[:, 1] * P + X[:, 2]] if first is None else first
    s = D[s, X[:, 3] * P + X[:, 4]]; s = D[s, X[:, 5] * P + X[:, 6]]
    return lang['out'][s]
