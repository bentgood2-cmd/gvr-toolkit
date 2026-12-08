"""Look for symmetry in NP instances (CNF-SAT).

Syntactic symmetry: signed variable permutations mapping the clause set to itself,
found exactly via nauty on the standard literal/clause colored graph.
Semantic symmetry: signed permutations mapping the *solution set* to itself
(needs the solutions, i.e. needs the problem solved).
Payoff: lex-leader symmetry-breaking predicates from the generators.
"""
import itertools, math, random, sys, time
import numpy as np
from pynauty import Graph, autgrp
from pysat.solvers import Glucose4

# ---------- instance families ----------
def rand3sat(n, ratio, seed):
    r = random.Random(seed); m = round(n * ratio); cls = set()
    while len(cls) < m:
        vs = r.sample(range(1, n + 1), 3)
        cls.add(tuple(sorted(v if r.random() < .5 else -v for v in vs)))
    return n, [list(c) for c in cls]

def php(m):  # m+1 pigeons into m holes: UNSAT
    v = lambda p, h: p * m + h + 1
    cls = [[v(p, h) for h in range(m)] for p in range(m + 1)]
    for h in range(m):
        for p, q in itertools.combinations(range(m + 1), 2):
            cls.append([-v(p, h), -v(q, h)])
    return (m + 1) * m, cls

def coloring(edges, nv, k):
    v = lambda u, c: u * k + c + 1
    cls = [[v(u, c) for c in range(k)] for u in range(nv)]
    for u in range(nv):
        for a, b in itertools.combinations(range(k), 2):
            cls.append([-v(u, a), -v(u, b)])
    for (a, b) in edges:
        for c in range(k):
            cls.append([-v(a, c), -v(b, c)])
    return nv * k, cls

def gnp(nv, p, seed):
    r = random.Random(seed)
    return [(a, b) for a, b in itertools.combinations(range(nv), 2) if r.random() < p]

def kneser(nn, kk):  # K(n,k): chromatic number n-2k+2, huge aut group S_n
    vs = list(itertools.combinations(range(nn), kk))
    return len(vs), [(i, j) for i, j in itertools.combinations(range(len(vs)), 2)
                     if not set(vs[i]) & set(vs[j])]

# ---------- syntactic symmetry via nauty ----------
def lit_node(l, n):  # +x -> x-1, -x -> n+x-1
    return l - 1 if l > 0 else n - l - 1

def syntactic_group(n, cls):
    N = 2 * n + len(cls); adj = {i: [n + i] for i in range(n)}
    for j, c in enumerate(cls):
        adj[2 * n + j] = [lit_node(l, n) for l in c]
    g = Graph(N, directed=False, adjacency_dict=adj,
              vertex_coloring=[set(range(2 * n)), set(range(2 * n, N))])
    t = time.perf_counter(); gens, s1, s2, orbits, norb = autgrp(g); dt = time.perf_counter() - t
    log2 = math.log2(s1) + s2 * math.log2(10)
    # literal permutation per generator: var -> signed var
    lp = []
    for gen in gens:
        f = {}
        for x in range(1, n + 1):
            y = gen[x - 1]
            f[x] = y + 1 if y < n else -(y - n + 1)
        if any(f[x] != x for x in f): lp.append(f)
    return log2, lp, dt

# ---------- lex-leader SBP (Aloul et al. linear encoding, one direction suffices) ----------
def lex_leader(gens, n, start):
    cls, nxt = [], start
    for f in gens:
        prev = None  # None == e_0 == true
        for x in range(1, n + 1):
            y = f[x]
            if y == x: continue
            pre = [] if prev is None else [-prev]
            cls.append(pre + [-x, y])                 # prefix equal -> x <= sigma(x)
            if y == -x: break                         # phase shift: equality impossible past here
            e = nxt; nxt += 1
            cls.append(pre + [-x, -y, e]); cls.append(pre + [x, y, e])
            prev = e
    return cls

def solve(n, cls, budget=1_000_000):
    s = Glucose4(bootstrap_with=cls); s.conf_budget(budget)
    t = time.perf_counter(); r = s.solve_limited(); dt = time.perf_counter() - t
    st = s.accum_stats(); s.delete()
    return r, dt, st.get('conflicts', 0)

# ---------- semantic symmetry (needs all solutions) ----------
def all_solutions(n, cls):
    X = ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1).astype(bool)
    ok = np.ones(1 << n, bool)
    for c in cls:
        sat = np.zeros(1 << n, bool)
        for l in c: sat |= X[:, l - 1] if l > 0 else ~X[:, -l - 1]
        ok &= sat
    return X[ok]

def semantic_group(n, S):
    N = 2 * n + len(S); adj = {i: [n + i] for i in range(n)}
    for j, s in enumerate(S):
        adj[2 * n + j] = [i if s[i] else n + i for i in range(n)]
    col = [set(range(2 * n))] + ([set(range(2 * n, N))] if len(S) else [])
    g = Graph(N, directed=False, adjacency_dict=adj, vertex_coloring=col)
    _, s1, s2, _, _ = autgrp(g)
    return math.log2(s1) + s2 * math.log2(10)

def row(*a): print(" | ".join(str(x) for x in a)); sys.stdout.flush()

if __name__ == "__main__":
    print("\n## A. Syntactic symmetry: how much is there?  (savings bound = log2|Aut| bits off 2^n)")
    row("family", "n vars", "clauses", "log2|Aut|", "#gens", "nauty s")
    for nv in [50, 100, 200, 400, 800]:
        for seed in range(3):
            n, c = rand3sat(nv, 4.26, seed); lg, gens, dt = syntactic_group(n, c)
            row(f"rand3sat@4.26 s{seed}", n, len(c), f"{lg:.2f}", len(gens), f"{dt:.4f}")
    for nv in [100, 400]:
        n, c = rand3sat(nv, 2.0, 0); lg, gens, dt = syntactic_group(n, c)
        row("rand3sat@2.0", n, len(c), f"{lg:.2f}", len(gens), f"{dt:.4f}")
    for m in [6, 8, 10, 14, 20]:
        n, c = php(m); lg, gens, dt = syntactic_group(n, c)
        row(f"PHP({m+1},{m})", n, len(c), f"{lg:.2f}  (=log2({m+1}!{m}!)={math.log2(math.factorial(m+1)*math.factorial(m)):.2f})", len(gens), f"{dt:.4f}")
    for nv in [30, 60]:
        e = gnp(nv, 0.25, 1); n, c = coloring(e, nv, 4); lg, gens, dt = syntactic_group(n, c)
        row(f"4-col G({nv},.25)", n, len(c), f"{lg:.2f}  (log2 4!={math.log2(24):.2f})", len(gens), f"{dt:.4f}")
    nv, e = kneser(7, 2); n, c = coloring(e, nv, 4); lg, gens, dt = syntactic_group(n, c)
    row("4-col Kneser(7,2)", n, len(c), f"{lg:.2f}  (log2(7!·4!)={math.log2(5040*24):.2f})", len(gens), f"{dt:.4f}")

    print("\n## B. Payoff: lex-leader SBPs from generators (Glucose4, 3M conflict budget)")
    row("instance", "result", "conflicts", "time s", "| +SBP result", "conflicts", "time s", "SBP clauses")
    insts = [(f"PHP({m+1},{m})", php(m)) for m in [7, 8, 9, 10]]
    nv, e = kneser(7, 2); insts.append(("4-col Kneser(7,2) [chi=5, UNSAT]", coloring(e, nv, 4)))
    nv, e = kneser(8, 2); insts.append(("5-col Kneser(8,2) [chi=6, UNSAT]", coloring(e, nv, 5)))
    for s in range(3): insts.append((f"rand3sat n=200 @4.26 s{s}", rand3sat(200, 4.26, s)))
    for name, (n, c) in insts:
        r0, t0, k0 = solve(n, c)
        lg, gens, _ = syntactic_group(n, c); sbp = lex_leader(gens, n, n + 1)
        r1, t1, k1 = solve(n, c + sbp)
        f = lambda r: {True: "SAT", False: "UNSAT", None: "BUDGET"}[r]
        row(name, f(r0), k0, f"{t0:.2f}", "| " + f(r1), k1, f"{t1:.2f}", len(sbp))

    print("\n## C. Semantic vs syntactic: symmetry that exists but is invisible without solving")
    row("instance", "n", "#solutions", "log2|Aut_syn|", "log2|Aut_sem|", "orbits≥2^n/|Aut_sem| on all 2^n")
    for ratio in [1.5, 3.0, 4.0]:
        for seed in range(3):
            n, c = rand3sat(16, ratio, 100 + seed)
            S = all_solutions(n, c); ls, _, _ = syntactic_group(n, c); lm = semantic_group(n, S)
            row(f"rand3sat@{ratio} s{seed}", n, len(S), f"{ls:.2f}", f"{lm:.2f}", "")
