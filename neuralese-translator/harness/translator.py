"""GVR neuralese translator (batched).
Gloss language: 'After step k, the running value is v.'  (k in 1..3, v in Z_23)

The translator NEVER reads gold intermediates. Gold (model.chain) is used only
in score.py for evaluation.

Generate : logit lens on latent h_k -> ranked candidate values (CODI probe_latent_token style top-k)
Verify   : V_sub  - re-encode gloss to a latent (prototype) and substitute; model's answer must not change
           V_pred - the gloss's English meaning plus the visible operands must predict the model's answer
           V_int  - step-role check: substituting prototypes of 3 other values must move the answer
                    to what the gloss semantics predicts (>=2 of 3)
Repair   : R1 next logit-lens candidates (top-3)
           R3 rebuild prototypes from verified glosses only, re-verify
           R2 pseudo-label probe trained on verified glosses (no gold), top-3, re-verify
           else abstain.
"""
import torch, random, numpy as np, sys
sys.path.insert(0, 'harness')
from model import *
from sklearn.linear_model import LogisticRegression

SEED = 20261214
K_TOP = 3
ALL_TESTS = ('sub', 'pred', 'int')


@torch.no_grad()
def encode(model, probs):
    pre = torch.tensor([prefix_tokens(p) for p in probs])
    lats, ans = run_latent(model, pre)
    return pre, torch.stack(lats, 1), ans.argmax(-1)          # (N,8), (N,3,d), (N,)


@torch.no_grad()
def lens(model, lat):
    return model.logits(lat)[..., :P]


@torch.no_grad()
def answers_with(model, pre, idx, ks, vecs, chunk=4096):
    """Batched: answer of item idx[r] when its latent ks[r] is replaced by vecs[r]."""
    idx = torch.as_tensor(idx, dtype=torch.long); ks = torch.as_tensor(ks, dtype=torch.long)
    out = torch.empty(len(idx), dtype=torch.long)
    for k in range(N_STEPS):
        rows = (ks == k).nonzero().flatten()
        for s in range(0, len(rows), chunk):
            r = rows[s:s + chunk]
            _, a = run_latent(model, pre[idx[r]], override={k: vecs[r]})
            out[r] = a.argmax(-1)
    return out


def build_prototypes(lat, gloss_vals, mask=None):
    d = lat.shape[-1]
    proto = torch.zeros(N_STEPS, P, d); have = torch.zeros(N_STEPS, P, dtype=torch.bool)
    for k in range(N_STEPS):
        for v in range(P):
            sel = gloss_vals[:, k] == v
            if mask is not None: sel = sel & mask[:, k]
            if sel.sum() > 0:
                proto[k, v] = lat[sel, k].mean(0); have[k, v] = True
    return proto, have


class Verifier:
    def __init__(s, model, proto, have):
        s.model, s.proto, s.have = model, proto, have

    def answer_with(s, pre_row, k, vec):
        return int(answers_with(s.model, pre_row[None], [0], [k], vec[None])[0])

    def check_batch(s, probs, pre, y0, items, use=ALL_TESTS):
        """items: list of (i, k, v). Returns list of dicts. Malformed -> safe reject, no crash."""
        res = [dict() for _ in items]
        good = []
        for r, (i, k, v) in enumerate(items):
            if not (isinstance(k, int) and not isinstance(k, bool) and 0 <= k < N_STEPS
                    and isinstance(v, int) and not isinstance(v, bool) and 0 <= v < P):
                res[r] = dict(ok=False, malformed=True)
            else:
                good.append(r)
        if not good: return res
        if 'pred' in use:
            for r in good:
                i, k, v = items[r]; res[r]['pred'] = consequence(probs[i], k, v) == int(y0[i])
        if 'sub' in use:
            rr = [r for r in good if s.have[items[r][1], items[r][2]]]
            for r in good: res[r]['sub'] = False
            if rr:
                a = answers_with(s.model, pre, [items[r][0] for r in rr], [items[r][1] for r in rr],
                                 torch.stack([s.proto[items[r][1], items[r][2]] for r in rr]))
                for r, ar in zip(rr, a.tolist()): res[r]['sub'] = ar == int(y0[items[r][0]])
        if 'int' in use:
            rows, owner, pred = [], [], []
            for r in good:
                i, k, v = items[r]
                rnd = random.Random(SEED * 31 + i * 7 + k)
                # only informative interventions: alternatives whose implied answer differs from the gloss's.
                # if fewer than 3 exist the latent's value is behaviourally unverifiable here -> V_int fails (abstain).
                cv = consequence(probs[i], k, v)
                alts = [a for a in range(P) if a != v and s.have[k, a] and consequence(probs[i], k, a) != cv]
                alts = rnd.sample(alts, min(3, len(alts)))
                res[r]['_nalt'] = len(alts)
                for a in alts:
                    rows.append((i, k, a)); owner.append(r); pred.append(consequence(probs[i], k, a))
            hits = {r: 0 for r in good}
            if rows:
                a = answers_with(s.model, pre, [x[0] for x in rows], [x[1] for x in rows],
                                 torch.stack([s.proto[x[1], x[2]] for x in rows]))
                for o, ar, p_ in zip(owner, a.tolist(), pred): hits[o] += ar == p_
            for r in good:
                res[r]['int'] = res[r].pop('_nalt') == 3 and hits[r] >= 2
        for r in good:
            res[r]['ok'] = all(res[r][t] for t in use)
        return res

    def check(s, prob, pre_row, y0, k, v, idx, use=ALL_TESTS):
        return s.check_batch([prob], pre_row[None], torch.tensor([y0]), [(0, k, v)], use)[0]


NC = 2 * P          # clusters per step
NAME_ITEMS = 30     # dev items used to name a centroid by intervention
NAME_THRESH = 0.8


def fit_named_clusters(model, probs, pre, lat):
    """Generator C (dev only): k-means on step-k latents; name each centroid by intervention.
    Name = value v whose implied answers the centroid reproduces on >= 80% of sampled dev items. No gold used."""
    from sklearn.cluster import KMeans
    out = []
    rnd = random.Random(SEED + 99)
    sample = rnd.sample(range(len(probs)), min(NAME_ITEMS, len(probs)))
    for k in range(N_STEPS):
        km = KMeans(n_clusters=NC, n_init=4, random_state=SEED).fit(lat[:, k].numpy())
        cents = torch.tensor(km.cluster_centers_, dtype=lat.dtype)
        idx = [i for _ in range(NC) for i in sample]
        vecs = cents.repeat_interleave(len(sample), 0)
        a = answers_with(model, pre, idx, [k] * len(idx), vecs).view(NC, len(sample))
        names, scores = [], []
        for c in range(NC):
            best_v, best_f = -1, 0.0
            for v in range(P):
                f = sum(int(a[c, j]) == consequence(probs[i], k, v) for j, i in enumerate(sample)) / len(sample)
                if f > best_f: best_v, best_f = v, f
            names.append(best_v if best_f >= NAME_THRESH else -1); scores.append(best_f)
        out.append(dict(km=km, cents=cents, names=names, scores=scores))
    return out


def cluster_prototypes(clusters, d):
    proto = torch.zeros(N_STEPS, P, d); have = torch.zeros(N_STEPS, P, dtype=torch.bool)
    for k, c in enumerate(clusters):
        for v in range(P):
            sel = [j for j, n in enumerate(c['names']) if n == v]
            if sel:
                best = max(sel, key=lambda j: c['scores'][j])
                proto[k, v] = c['cents'][best]; have[k, v] = True
    return proto, have


def translate(model, probs, dev_state=None, stages=('G', 'R1', 'C', 'R3', 'R2'), use=ALL_TESTS):
    pre, lat, y0 = encode(model, probs)
    rank = lens(model, lat).argsort(-1, descending=True)        # (N,3,P)
    N = len(probs)
    if dev_state is None:
        proto, have = build_prototypes(lat, rank[..., 0])
    else:
        proto, have = dev_state['proto0'], dev_state['have0']
    ver = Verifier(model, proto, have)
    acc = -torch.ones(N, N_STEPS, dtype=torch.long)
    src = [['abstain'] * N_STEPS for _ in range(N)]
    calls = [0]

    def try_rank(cand_fn, tag, verifier, n_cands):
        for c in range(n_cands):
            miss = [(i, k) for i in range(N) for k in range(N_STEPS) if acc[i, k] < 0]
            items = [(i, k, cand_fn(i, k, c)) for i, k in miss]
            items = [it for it in items if it[2] is not None]
            if not items: return
            calls[0] += len(items)
            for (i, k, v), r in zip(items, verifier.check_batch(probs, pre, y0, items, use)):
                if r['ok']: acc[i, k] = v; src[i][k] = tag

    lens_c = lambda i, k, c: int(rank[i, k, c])
    try_rank(lens_c, 'G', ver, 1)
    if 'R1' in stages:
        try_rank(lambda i, k, c: int(rank[i, k, c + 1]), 'R1', ver, K_TOP - 1)
    clusters = None
    if 'C' in stages:
        if dev_state is None:
            clusters = fit_named_clusters(model, probs, pre, lat)
        else:
            clusters = dev_state['clusters']
        protoC, haveC = cluster_prototypes(clusters, lat.shape[-1])
        verC = Verifier(model, protoC, haveC)
        cand = {}
        for k, c in enumerate(clusters):
            named = [j for j, n in enumerate(c['names']) if n >= 0]
            if not named: continue
            dist = torch.cdist(lat[:, k], c['cents'][named])          # (N, n_named)
            order = dist.argsort(1)
            vals = []
            for i in range(len(probs)):
                seen_v = []
                for j in order[i].tolist():
                    v = c['names'][named[j]]
                    if v not in seen_v: seen_v.append(v)
                    if len(seen_v) == K_TOP: break
                vals.append(seen_v)
            cand[k] = vals
        def clus_c(i, k, c_):
            if k not in cand or c_ >= len(cand[k][i]): return None
            return cand[k][i][c_]
        try_rank(clus_c, 'C', verC, K_TOP)
    proto2, have2, ver2 = proto, have, ver
    if 'R3' in stages:
        if dev_state is None:
            proto2, have2 = build_prototypes(lat, acc, mask=acc >= 0)
        else:
            proto2, have2 = dev_state['proto2'], dev_state['have2']
        ver2 = Verifier(model, proto2, have2)
        try_rank(lens_c, 'R3', ver2, K_TOP)
    probes = None
    if 'R2' in stages:
        if dev_state is None:
            probes = []
            for k in range(N_STEPS):
                m = acc[:, k] >= 0
                if len(set(acc[m, k].tolist())) < 2: probes.append(None); continue
                probes.append(LogisticRegression(max_iter=2000).fit(lat[m, k].numpy(), acc[m, k].numpy()))
        else:
            probes = dev_state['probes']
        ptop = {}
        for k in range(N_STEPS):
            if probes[k] is None: continue
            pr = probes[k].predict_proba(lat[:, k].numpy())
            ptop[k] = probes[k].classes_[np.argsort(-pr, 1)[:, :K_TOP]]
        def probe_c(i, k, c):
            if k not in ptop or c >= ptop[k].shape[1]: return None
            return int(ptop[k][i, c])
        try_rank(probe_c, 'R2', ver2, K_TOP)
    state = dict(proto0=proto, have0=have, proto2=proto2, have2=have2, probes=probes, clusters=clusters)
    return dict(pre=pre, lat=lat, y0=y0, lens_top1=rank[..., 0], accepted=acc, src=src,
                verifier_calls=calls[0], state=state, ver=ver2)
