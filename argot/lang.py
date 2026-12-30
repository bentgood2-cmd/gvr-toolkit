"""The Argot language: primitives invented by compression, a parser, an optimising compiler, and four ways to run a program.
A program denotes a total function on states (a tuple f with f[s] = next state), so two programs are equal iff their tuples are equal."""
import itertools, math, re, random, numpy as np, torch
from argot_model import P
from extract import INSTR, run, read_state

OPCH = '+-*'                       # how the three operator tokens are written on the input side
def iname(i): return f'{OPCH[INSTR[i][0]]}{INSTR[i][1]}'
IDX = {iname(i): i for i in range(len(INSTR))}


# ---------- inventing primitives ----------
def bfs(gens, n, cap=20000):
    """Shortest word for every function reachable from the generators. Returns {function: (length, last generator, previous function)}."""
    e = tuple(range(n)); seen = {e: (0, None, None)}; frontier = [e]
    G = [tuple(g) for g in gens]
    while frontier and len(seen) < cap:
        nxt = []
        for f in frontier:
            d = seen[f][0] + 1
            for gi, g in enumerate(G):
                h = tuple([g[s] for s in f])
                if h not in seen: seen[h] = (d, gi, f); nxt.append(h)
        frontier = nxt
    return seen


def word(seen, f):
    w = []
    while seen[f][1] is not None: w.append(seen[f][1]); f = seen[f][2]
    return w[::-1]


def cost(gens, targets, n):
    """Description length in bits: a table per primitive plus a word per surface instruction (the compression objective of Stitch/DreamCoder)."""
    seen = bfs(gens, n)
    if any(t not in seen for t in targets): return math.inf
    return len(gens) * n * math.log2(n) + sum((seen[t][0] + 1) * math.log2(len(gens) + 1) for t in targets)


def invent(D, seed=0, restarts=3):
    """Local search for the cheapest primitive set that still expresses every instruction the model understands."""
    n = len(D); targets = [tuple(int(v) for v in D[:, i]) for i in range(D.shape[1])]
    uniq = sorted(set(targets)); ident = tuple(range(n)); cand = [u for u in uniq if u != ident]
    rng = random.Random(seed); best = (math.inf, None)
    for _ in range(restarts):
        cur = list(cand); c = cost(cur, targets, n)
        improved = True
        while improved:
            improved = False
            for g in rng.sample(cur, len(cur)):                       # drop
                t = [x for x in cur if x != g]
                if t and (k := cost(t, targets, n)) < c: cur, c, improved = t, k, True
            if len(cur) <= 8:                                         # swap
                for g in list(cur):
                    if g not in cur: continue
                    for h in cand:
                        if h in cur: continue
                        t = [h if x == g else x for x in cur]
                        if (k := cost(t, targets, n)) < c: cur, c, improved = t, k, True; break
        if c < best[0]: best = (c, cur)
    raw = len(uniq) * n * math.log2(n) + len(targets) * math.log2(len(uniq))
    return best[1], best[0], raw


def describe(f, out):
    """A human label, checked on every state against what the states print. 'opN' if no simple description fits."""
    pr = [int(v) for v in out]; q = [pr[s] for s in f]
    if len(set(q)) == 1: return f'set{q[0]}'
    for c in range(P):
        if all(b == (a + c) % P for a, b in zip(pr, q)): return f'add{c}' if c <= P // 2 else f'sub{P - c}'
    for c in range(P):
        if all(b == (a * c) % P for a, b in zip(pr, q)): return f'mul{c}'
    return None


class Language:
    def __init__(s, ex, seed=0):
        s.ex, s.n, s.D, s.out = ex, ex['N'], ex['D'], ex['out']
        s.surface = [tuple(int(v) for v in s.D[:, i]) for i in range(len(INSTR))]
        gens, s.bits, s.raw_bits = invent(s.D, seed)
        s.prims = {}
        for j, g in enumerate(gens): s.prims[describe(g, s.out) or f'op{j}'] = g
        s.closure = bfs(list(s.prims.values()), s.n)
        s.ident = tuple(range(s.n)); s.by_print = {int(v): z for z, v in enumerate(s.out)}
        s.one = {}
        for i, f in enumerate(s.surface): s.one.setdefault(f, i)
        s.nop = s.one.get(s.ident)

    def spell(s, f):
        """Shortest word in primitives for f, run-length written."""
        if f not in s.closure: return None
        names = list(s.prims); w = [names[g] for g in word(s.closure, f)]
        return ' '.join(k if m == 1 else f'{k}^{m}' for k, m in ((k, len(list(g))) for k, g in itertools.groupby(w))) or 'nop'

    # ---------- parser: source -> tree ----------
    def parse(s, src):
        toks = re.findall(r'[{}]|\^\d+|[^\s{}^]+|\S', re.sub(r'#.*', '', src)); defs = {}; pos = 0
        def need(t):
            nonlocal pos
            if pos >= len(toks) or toks[pos] != t: raise SyntaxError(f"expected '{t}' at token {pos}")
            pos += 1
        def number(what):
            nonlocal pos
            if pos >= len(toks) or not toks[pos].isdigit(): raise SyntaxError(f'{what} needs a whole number')
            pos += 1; return int(toks[pos - 1])
        def block():
            need('{'); b = body(True); need('}'); return b
        def body(inner):
            nonlocal pos; out = []
            while pos < len(toks) and toks[pos] != '}':
                t = toks[pos]; pos += 1
                if t == 'def':
                    name = toks[pos] if pos < len(toks) else ''; pos += 1
                    if not re.fullmatch(r'[A-Za-z_]\w*', name) or name in s.prims or name in ('def', 'repeat', 'when', 'else', 'nop'):
                        raise SyntaxError(f"bad or reserved name '{name}'")
                    defs[name] = block(); continue
                if t == 'repeat': n = number('repeat'); node = ('rep', n, block())
                elif t == 'when':
                    v = number('when')
                    if v not in s.by_print: raise SyntaxError(f'no state prints {v}')
                    a = block(); b = []
                    if pos < len(toks) and toks[pos] == 'else': pos += 1; b = block()
                    node = ('when', v, a, b)
                elif t in defs: node = ('seq', defs[t])
                elif t == 'nop': node = ('seq', [])
                elif t in s.prims: node = ('f', t, s.prims[t])
                elif t in IDX: node = ('f', t, s.surface[IDX[t]])
                else: raise SyntaxError(f"unknown word '{t}'")
                if pos < len(toks) and toks[pos][0] == '^' and toks[pos] != '^': node = ('rep', int(toks[pos][1:]), [node]); pos += 1
                out.append(node)
            if pos < len(toks) and not inner: raise SyntaxError("unmatched '}'")
            return out
        return body(False)

    # ---------- meaning ----------
    def fn(s, tree):
        f = s.ident
        for t in tree:
            if t[0] == 'f': g = t[2]
            elif t[0] == 'seq': g = s.fn(t[1])
            elif t[0] == 'rep':
                g, b, k = s.ident, s.fn(t[2]), t[1]
                while k:                                               # square and multiply: repeat 1000000 costs 20 steps
                    if k & 1: g = tuple(b[x] for x in g)
                    b = tuple(b[x] for x in b); k >>= 1
            else:
                a, b, z = s.fn(t[2]), s.fn(t[3]), s.by_print[t[1]]
                g = tuple(a[x] if x == z else b[x] for x in range(s.n))
            f = tuple(g[x] for x in f)
        return f

    # ---------- compiler ----------
    def native(s, f):
        """All pairs (i, j) of the model's own instructions with the same meaning as f; a program with such a pair fits in one forward pass."""
        r = []
        if f in s.one: r.append((s.one[f], s.nop)) if s.nop is not None else None
        for g, i in s.one.items():
            h = {}                                                     # need j with j(g(x)) = f(x)
            if any(h.setdefault(a, b) != b for a, b in zip(g, f)): continue
            for k, j in s.one.items():
                if all(k[a] == b for a, b in h.items()): r.append((i, j))
        return r

    def compile(s, tree):
        """Machine code: a list of ('run', i, j) and ('when', state, code, code). One 'run' = one forward pass of the network."""
        f = s.fn(tree); nat = s.native(f)
        if f == s.ident: return []
        if nat: return [('run',) + nat[0]]
        code, seg = [], s.ident
        def flush():
            nonlocal seg
            if seg == s.ident: return
            nat = s.native(seg)
            if nat: code.append(('run',) + nat[0])
            else:                                                      # outside two instructions: emit its primitive word in pairs
                w = [s.one[list(s.prims.values())[g]] for g in word(s.closure, seg)]
                w += [s.nop] * (len(w) % 2)
                code.extend(('run', w[q], w[q + 1]) for q in range(0, len(w), 2))
            seg = s.ident
        def walk(tr):
            nonlocal seg
            for t in tr:
                g = s.fn([t])
                h = tuple(g[x] for x in seg)
                if h in s.closure: seg = h; continue                   # fold as long as the result is still expressible
                if t[0] == 'seq': walk(t[1])
                elif t[0] == 'rep':
                    for _ in range(t[1]): walk(t[2])
                elif t[0] == 'when': flush(); code.append(('when', s.by_print[t[1]], s.compile(t[2]), s.compile(t[3])))
                else: flush(); seg = g
        walk(tree); flush(); return code

    def show(s, code):
        o = []
        for c in code:
            if c[0] == 'run': o.append(f'[{iname(c[1])} {iname(c[2])}]')
            else: o.append(f'when {int(s.out[c[1]])} ({s.show(c[2])}) else ({s.show(c[3])})')
        return ' ; '.join(o) or '(nothing)'

    # ---------- machines ----------
    def interp(s, f, xs):
        return [int(s.out[f[s.by_print[x]]]) for x in xs]

    def pass_(s, model, zs, ij):
        """One ordinary forward pass per item, no intervention: an input the model itself turns into state z, then two instructions."""
        pr = [s.ex['loader'][z][0] + tuple(INSTR[i]) + tuple(INSTR[j]) for z, (i, j) in zip(zs, ij)]
        return run(model, pr)[1]

    def execute(s, model, code, xs):
        """Run compiled code on the network. Returns printed answers and forward passes used per item (a list)."""
        z = [s.by_print[x] for x in xs]; n = [0] * len(xs)
        def go(code, idx):
            for c in code:
                if not idx: return
                if c[0] == 'run':
                    a = s.pass_(model, [z[q] for q in idx], [(c[1], c[2])] * len(idx))
                    for q, v in zip(idx, a): z[q] = s.by_print.get(int(v), 0); n[q] += 1
                else:
                    A = [q for q in idx if z[q] == c[1]]; B = [q for q in idx if z[q] != c[1]]
                    go(c[2], A); go(c[3], B)
        go(code, list(range(len(xs))))
        return [int(s.out[q]) for q in z], n


def latent_cpu(L, model, progs, xs):
    """Model as a CPU: write a state into a thought, let the network run ONE instruction, read the next thought, repeat.
    progs: equal-length lists of surface instruction indices. No text goes in or out between instructions."""
    ex = L.ex; loc = [int(np.where(ex['to'][0] == z)[0][0]) for z in range(L.n)]
    z = np.array([L.by_print[x] for x in xs]); r = random.Random(1)
    for t in range(len(progs[0])):
        pr = [(r.randrange(P), r.randrange(3), r.randrange(P)) + INSTR[p[t]] + (r.randrange(3), r.randrange(P)) for p in progs]
        lat, _ = run(model, pr, {0: ex['states'][0]['rep'][[loc[q] for q in z]]})
        z = read_state(ex, 1, lat[1])
    return [int(L.out[q]) for q in z]


def text_chain(L, model, progs, xs, load=False):
    """Baseline without the language: feed the source program a few instructions at a time and paste each printed answer back in."""
    v = list(xs); n = len(progs[0]); w = 2 if load else 3; calls = 0
    for t in range(0, n, w):
        pr = []
        for q, p in enumerate(progs):
            c = [INSTR[i] for i in p[t:t + w]]; c += [INSTR[L.nop]] * (w - len(c))
            head = L.ex['loader'][L.by_print[v[q]]][0] if load else (v[q],)
            pr.append(sum(c, tuple(head)))
        v = [int(a) for a in run(model, pr)[1]]; calls += 1
    return v, calls
