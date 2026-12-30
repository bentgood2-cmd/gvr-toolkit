"""Generate, verify, repair, applied to a model's weights. For each sentence the model misreads:
 generate: a closed-form patch that gives the sentence's last word the meaning of an understood sentence;
 verify:   the target is fixed on new numbers, no understood sentence is lost, ordinary maths is not disturbed;
 repair:   on failure, try another layer, donor or strength; if none passes, discard and leave the weights alone."""
import sys, json, random, functools, copy; sys.path.insert(0, '../multi'); from lm import *
REG = dict(codi=0, coconut=1)
def gsm(split): return [(j['question'].strip().replace('  ', ' '), float(j['answer'].split('####')[1].replace(',', ''))) for j in map(json.loads, open(f'gsm_{split}.jsonl'))]
class Bench:
    def __init__(b, name, scenes, seed):
        b.M, b.sl, b.S, b.r = LM(name), REG[name], scenes, random.Random(seed); b.M.go = functools.partial(b.M.go, budget=5000); b.keys = [(s, v) for s in scenes for v, _ in scenes[s]['verbs']]; b.true = {(s, v): g for s in scenes for v, g in scenes[s]['verbs']}
        tr = gsm('train'); random.Random(3).shuffle(tr); b.cov, b.val = [q for q, _ in tr[:400]], tr[400:800]; b.vg = np.array([g for _, g in b.val]); b.Ci = {}
    def item(b, key, part, r):
        s = b.S[key[0]]
        while 1:
            a, x = r.randint(12, 40), r.randint(2, 19)
            if a > x and a != 2 * x: break
        n, l = r.choice(s['nouns'][part]), r.choice(s['lead'][part]); head = s['start'].format(a=a) + f'{l}{x} {n} {key[1]}.'
        tail = r.choice([v for v, g in s['verbs'] if g < 0]); y = r.randint(2, 9); return dict(head=head, text=head + f' {y} {r.choice(s["nouns"][part])} {tail}.' + s['ask'], a=a, x=x)
    def reads(b, keys, part, n, r):
        """{key: (share read as adding, share read as subtracting)} from the register thought."""
        J = [(k, b.item(k, part, r)) for k in keys for _ in range(n)]; s = b.M.show(b.M.go([j['text'] for _, j in J], stop=b.sl)[0][:, b.sl]); o = {k: [0, 0] for k in keys}
        for (k, j), t in zip(J, s): o[k][0] += t == j['a'] + j['x']; o[k][1] += t == j['a'] - j['x']
        return {k: (v[0] / n, v[1] / n) for k, v in o.items()}
    def right(b, R): return {k: R[k][0 if b.true[k] > 0 else 1] for k in R}
    @torch.no_grad()
    def at_last(b, items, L):
        """MLP activation and residual at the sentence's last word, layer L, averaged."""
        K, R, st = [], [], {}; B = b.M.m.transformer.h[L]; h1 = B.mlp.c_proj.register_forward_pre_hook(lambda m, i: st.__setitem__('k', i[0])); h2 = B.register_forward_hook(lambda m, i, o: st.__setitem__('r', o[0] if isinstance(o, tuple) else o))
        for j in items: ids = b.M.tok(j['head']).input_ids[:-1]; b.M.m.transformer(torch.tensor([ids])); K.append(st['k'][0, -1].clone()); R.append(st['r'][0, -1].clone())
        h1.remove(); h2.remove(); return torch.stack(K).mean(0), torch.stack(R).mean(0)
    @torch.no_grad()
    def inv(b, L):
        if L not in b.Ci:
            C = torch.zeros(3072, 3072); n = 0; st = {}; h = b.M.m.transformer.h[L].mlp.c_proj.register_forward_pre_hook(lambda m, i: st.__setitem__('k', i[0]))
            for q in b.cov: b.M.m.transformer(torch.tensor([b.M.tok(q + b.M.suffix).input_ids])); k = st['k'][0]; C += k.T @ k; n += len(k)
            h.remove(); C /= n; b.Ci[L] = torch.linalg.inv(C + 1e-2 * C.diag().mean() * torch.eye(3072))
        return b.Ci[L]
    def patch(b, key, donor, L, scale, protect, r):
        """Rank-1 change wanted at the target's activation, zero change wanted at the activations of protected sentences."""
        kb, rb = b.at_last([b.item(key, 'A', r) for _ in range(16)], L); _, rg = b.at_last([b.item(donor, 'A', r) for _ in range(16)], L); K = [kb]; D = [scale * (rg - rb)]
        for p in protect: K.append(b.at_last([b.item(p, 'A', r) for _ in range(3)], L)[0]); D.append(torch.zeros(768))
        K, D = torch.stack(K), torch.stack(D); T = K @ b.inv(L); G = T @ K.T; return T.T @ torch.linalg.solve(G + 1e-3 * G.diag().mean() * torch.eye(len(G)), D)
    def add(b, L, W, s=1.): b.M.m.transformer.h[L].mlp.c_proj.weight.data.add_(s * W)
    def maths(b, qs=None): return b.M.go([q for q, _ in (qs or b.val)])[1]
FIX, LOSS, CHG, NET = .8, .15, .03, .01
def run_loop(b, log, tries=((3, 1.), (2, 1.), (4, 1.), (3, 1.4)), n_donor=2, say=print):
    """Accepted patches stay in the weights. log gets one record per misread sentence."""
    r = b.r; R0 = b.right(b.reads(b.keys, 'A', 24, r)); bad = sorted([k for k in b.keys if R0[k] < .5], key=lambda k: R0[k]); say('sentences', len(b.keys), 'misread', len(bad), [' / '.join(k) for k in bad]); m0 = b.maths(); base = (m0 == b.vg).mean(); say('maths before', round(float(base), 4))
    log['screen'] = {'/'.join(k): v for k, v in R0.items()}; log['jobs'] = []; W = {}; good = {k for k in b.keys if R0[k] >= .8}
    for k in bad:
        now = b.right(b.reads([k], 'A', 24, r))[k]; J = dict(sentence='/'.join(k), before=R0[k], now=now, attempts=[], outcome='discarded'); log['jobs'].append(J)
        if now >= FIX: J['outcome'] = 'already fixed by an earlier patch'; good.add(k); say(k, J['outcome']); continue
        same = [d for d in good if d[0] == k[0] and b.true[d] == b.true[k]]; any_ = [d for d in good if b.true[d] == b.true[k] and d[0] != k[0]]; donors = sorted(same, key=lambda d: -R0[d])[:n_donor] or sorted(any_, key=lambda d: -R0[d])[:n_donor]
        for (L, sc), d in [(t, d) for t in tries for d in donors]:
            P = b.patch(k, d, L, sc, sorted(good), r); b.add(L, P); a = dict(layer=L, scale=sc, donor='/'.join(d)); J['attempts'].append(a)
            a['fixed'] = b.right(b.reads([k], 'A', 32, r))[k]; ok = a['fixed'] >= FIX
            if ok: now_ = b.right(b.reads(sorted(good), 'A', 12, r)); drop = {'/'.join(g): round(R0[g] - now_[g], 2) if R0[g] >= .8 else round(.8 - now_[g], 2) for g in good if now_[g] < .8 - LOSS}; a['lost'] = drop; ok = not drop
            if ok: m = b.maths(); a['changed'] = float((m != m0).mean()); a['net'] = float((m == b.vg).mean() - base); ok = a['net'] >= -NET and a['changed'] <= CHG + .01 * len(W)
            a['accepted'] = bool(ok); say(k, a, flush=True)
            if ok: J['outcome'] = 'fixed'; good.add(k); W.setdefault(L, []).append(P); break
            b.add(L, P, -1.)
    log['accepted'] = sum(len(v) for v in W.values()); return {L: sum(v) for L, v in W.items()}
