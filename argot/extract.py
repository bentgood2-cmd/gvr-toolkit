"""Argot extraction: recover an executable language from a latent reasoner.
Blind: uses only input tokens, the model's latents, and the model's own printed answers.
States   = classes of latents that are interchangeable in behaviour.
Opcodes  = (operator token, operand token) -> learned transition over states.
Nothing here knows the tokens are numbers or that the operators are arithmetic."""
import random, numpy as np, torch
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from argot_model import P, N_STEPS, EOT, prefix_tokens, sample_problem, run_latent

INSTR = [(o, y) for o in range(3) for y in range(P)]      # the 69 surface instructions
SLOT = {0: (3, 4), 1: (5, 6)}                             # latent k is followed by the instruction at these problem positions
SAME, RARE, ACCEPT = 0.5, 0.2, 0.95                      # same-state pairs agree near 1, others near 0.04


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


@torch.no_grad()
def inject(model, probe, k, X, bs=4096):
    """Answers for every (thought, probe) pair with latent k := thought. Same result as run(..., override), without recomputing earlier latents."""
    L, _ = run(model, probe); n, q = len(X), len(probe); o = []
    base = model.tok(torch.tensor([prefix_tokens(p) for p in probe]))
    base = torch.cat([base] + [L[j][:, None] for j in range(k)], 1); eot = model.tok(torch.tensor([EOT]))
    step = max(1, bs // q)
    for i in range(0, n, step):
        x = X[i:i + step]; m = len(x); e = torch.cat([base.repeat(m, 1, 1), x.repeat_interleave(q, 0)[:, None]], 1)
        for _ in range(k + 1, N_STEPS): e = torch.cat([e, model.hidden(e)[:, -1:]], 1)
        e = torch.cat([e, eot.expand(m * q, 1, -1)], 1); o.append(model.logits(model.hidden(e)[:, -1])[:, :P].argmax(-1).reshape(m, q))
    return torch.cat(o).numpy()


def majority(v, n):
    c = np.bincount(v[v >= 0], minlength=n)
    return int(c.argmax()), c.max() / max(1, len(v))


def find_states(model, lat, k, rng, n_probe=32, n_sample=700, n_more=2500, n_short=10):
    """States by consequence. Write real thoughts into the same probe problems; two thoughts are the same state iff the model then answers
    alike. Geometry plays no part in the definition. A linear reader is fitted afterwards, only to recognise a state when it appears."""
    probe = [sample_problem(rng) for _ in range(n_probe)]; X = lat[:n_sample]
    sig = inject(model, probe, k, X)
    # leader clustering, then two rounds of reassignment to the majority answers of each class
    leaders = []
    for i in range(n_sample):
        if not leaders or (sig[leaders] == sig[i]).mean(1).max() < SAME: leaders.append(i)
    cons = sig[leaders]
    for _ in range(2):
        ag = (sig[:, None] == cons[None]).mean(-1); lab = np.where(ag.max(1) >= SAME, ag.argmax(1), -1)
        size = np.bincount(lab[lab >= 0], minlength=len(cons)); keep = np.where(size >= RARE * np.median(np.sort(size)[-max(1, len(size) // 2):]))[0]
        cons = np.array([[np.bincount(sig[lab == c, q]).argmax() for q in range(n_probe)] for c in keep])
    # merge classes whose majority answers coincide
    uniq = []
    for c in cons:
        if not uniq or max((c == u).mean() for u in uniq) < SAME: uniq.append(c)
    cons = np.array(uniq); ag = (sig[:, None] == cons[None]).mean(-1); lab = np.where(ag.max(1) >= SAME, ag.argmax(1), -1); n = len(cons)
    ok = lab >= 0
    if n < 2: return dict(n=n, stray=float((~ok).mean()))
    # exemplar for writing: the real thought whose answers match its class best
    rep = torch.stack([X[int(np.where(lab == z)[0][ag[lab == z, z].argmax()])] for z in range(n)])
    # cheap extra labels for the reader: the probes on which classes differ most
    q = np.argsort([-len(set(cons[:, j])) for j in range(n_probe)])[:n_short]; Y = lat[n_sample:n_sample + n_more]
    g2 = (inject(model, [probe[j] for j in q], k, Y)[:, None] == cons[None][:, :, q]).mean(-1); ok2 = g2.max(1) >= 0.8
    TX = np.concatenate([X[torch.tensor(ok)].numpy(), Y[torch.tensor(ok2)].numpy()]); Ty = np.concatenate([lab[ok], g2.argmax(1)[ok2]])
    clf = LinearDiscriminantAnalysis(solver='lsqr', shrinkage='auto').fit(TX, Ty)
    return dict(n=n, rep=rep, W=torch.tensor(clf.coef_, dtype=lat.dtype), b=torch.tensor(clf.intercept_, dtype=lat.dtype), stray=float((~ok).mean()),
                fidelity=float(ag[ok, lab[ok]].mean()), two=n == 2)


def assign(st, x):
    s = (x @ st['W'].T + st['b'])
    return (s[:, 0] > 0).long().numpy() if st['two'] else s.argmax(1).numpy()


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
    ns = [s['n'] for s in st]; say('states per step', ns, 'stray', [round(s['stray'], 3) for s in st], 'fidelity', [round(s.get('fidelity', 0), 3) for s in st])
    if len(set(ns)) != 1: raise Abstain(f'step alphabets differ in size {ns}: no shared language')
    if ns[0] < 2: raise Abstain('only one state: thoughts carry nothing')
    N = ns[0]
    D0, c0 = transition(model, st[0], 0, st[1], rng); D1, c1 = transition(model, st[1], 1, st[2], rng)
    say('transition confidence', round(c0.mean(), 4), round(c1.mean(), 4))
    score, p01, p12 = align(D0, D1, N); say('cross-step alignment', round(float(score), 4))
    if score < ACCEPT: raise Abstain(f'instructions mean different things at different steps (alignment {max(score, 0):.3f})')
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
