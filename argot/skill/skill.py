"""Install an Argot program in a model's weights under a made-up word. The compiler turns the program into the shortest sentences with the same effect; the
word's sentence is then given, token by token, the internal pattern those sentences have, by a closed-form edit of one MLP output matrix."""
import sys, json, random, functools; sys.path.insert(0, '../multi'); from lm import *
def gsm(split): return [(j['question'].strip().replace('  ', ' '), float(j['answer'].split('####')[1].replace(',', ''))) for j in map(json.loads, open(f'gsm_{split}.jsonl'))]
SAM = ('Sam has {a} marbles.', ' How many marbles does Sam have now?'); TAILS = [' He loses {y} marbles.', ' He buys {y} more marbles.', ' He gives away {y} marbles.']
class Rig:
    def __init__(s, name='codi', slots=(0, 2)):
        s.M = LM(name); s.M.go = functools.partial(s.M.go, budget=5000); s.slots = slots; tr = gsm('train'); random.Random(3).shuffle(tr); s.cov, s.val = [q for q, _ in tr[:400]], tr[400:800]; s.Ci = {}
    def T(s, t): return s.M.tok(t).input_ids
    @torch.no_grad()
    def inv(s, L):
        if L not in s.Ci:
            C = torch.zeros(3072, 3072); n = 0
            for q in s.cov: k = s.acts(q, L)[0]; C += k.T @ k; n += len(k)
            C /= n; s.Ci[L] = torch.linalg.inv(C + 1e-2 * C.diag().mean() * torch.eye(3072))
        return s.Ci[L]
    @torch.no_grad()
    def acts(s, text, L):
        st = {}; B = s.M.m.transformer.h[L]; h1 = B.mlp.c_proj.register_forward_pre_hook(lambda m, i: st.__setitem__('k', i[0][0])); h2 = B.register_forward_hook(lambda m, i, o: st.__setitem__('r', (o[0] if isinstance(o, tuple) else o)[0]))
        s.M.m.transformer(torch.tensor([s.T(text)])); h1.remove(); h2.remove(); return st['k'], st['r']
    def seg(s, pre, sent, L, starts, frame=SAM):
        """MLP activations and residuals over the tokens of `sent`, averaged over starting numbers."""
        K = R = 0
        for a in starts: h = frame[0].format(a=a) + pre; b = len(s.T(h)); k, r = s.acts(h + sent, L); K = K + k[b:]; R = R + r[b:]
        return K / len(starts), R / len(starts)
    def edits(s, host, donor, L, starts, pres=('',), word=None):
        """Align the last tokens of the host sentence with the donor's tokens. One (key, change) pair per aligned token and context."""
        E = []
        for p in pres:
            kh, rh = s.seg(p, host, L, starts); _, rd = s.seg(p, donor, L, starts); n = min(len(rd), len(rh))
            if word: assert len(s.T(host[host.index(word):])) >= len(rd), 'the sentence is too short to hold this program after its new word'
            E += [(kh[-j], rd[-j] - rh[-j]) for j in range(1, n + 1)]
        return E
    def solve(s, L, E, protect=()):
        K = torch.stack([k for k, _ in E] + [k for t in protect for k in s.acts(t, L)[0][-4:]]); D = torch.zeros(len(K), 768); D[:len(E)] = torch.stack([d for _, d in E]); T = K @ s.inv(L); G = T @ K.T
        return T.T @ torch.linalg.solve(G + 1e-3 * G.diag().mean() * torch.eye(len(G)), D)
    def add(s, L, W, k=1.): s.M.m.transformer.h[L].mlp.c_proj.weight.data.add_(k * W)
    def score(s, sent, f, n, r, before=False, frame=SAM):
        """Final answers on problems that use the word: alone with a step after it, or (before=True) with a step in front of it."""
        P = []
        while len(P) < n:
            a, y, t = r.randint(5, 35), r.randint(2, 9), r.choice(TAILS); g = lambda v: v + y if 'buys' in t else v - y; v = f(g(a)) if before else g(f(a))
            if (g(a) if before else f(a)) > 0 and v > 0: P.append((frame[0].format(a=a) + (t.format(y=y) + sent if before else sent + t.format(y=y)) + frame[1], v))
        x = s.M.go([p for p, _ in P])[1]; return round(float((x == np.array([v for _, v in P])).mean()), 3)
