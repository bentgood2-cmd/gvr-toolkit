"""Route validity (scoring only; reads reference solutions).
A gloss y = E(question numbers) is route-valid if some completion F(y, atoms) with at most BUDGET extra operands reproduces the
reference answer as a function of the question's numbers: at the real values and at K random substitutions of every distinct
question value (the reference program is re-executed under each substitution). Atoms of F: the question's distinct values
(substituted) and the reference's literal inputs that are not question values (fixed). No free constants. y appears once.
Every binary tree with y as one leaf is a spine from y to the root with arbitrary sibling subtrees, so the search walks the spine
and looks sibling subtrees up in a hash of all subtrees with <= BUDGET leaves. Atoms also include the reference's intermediate
results except the final answer. No spine value may equal a proper subexpression of the gloss: a completion may not undo the
gloss (6 + 125 completed as (y - 125) * R is not a route through y)."""
import random, re, sys
sys.path.insert(0, '/home/claude/codi_real')
import audit as A, audit8 as B, audit9 as G

BUDGET, K, SEED = 3, 4, 12
INTERMEDIATES = True
NO_UNDO = True       # no spine value may equal a proper subexpression of the gloss (no undoing the gloss)


def key(vec):
    if vec is None or any(v is None or v != v or abs(v) > 1e12 for v in vec): return None
    return tuple(float(f'{v:.9g}') + 0.0 for v in vec)


def op(o, a, b):
    out = []
    for x, y in zip(a, b):
        if x is None or y is None: return None
        if o == '+': out.append(x + y)
        elif o == '-': out.append(x - y)
        elif o == '*': out.append(x * y)
        else:
            if y == 0: return None
            out.append(x / y)
    return out


def points(qvals, rng_seed=SEED):
    distinct = sorted({v for v in qvals})
    rng = random.Random(rng_seed)
    pts = [{v: v for v in distinct}]
    for _ in range(K): pts.append({v: float(rng.randint(2, 50)) for v in distinct})
    return distinct, pts


def ref_literals(steps, qvals):
    lits = []
    for k, (expr, _) in enumerate(steps):
        for xx in re.findall(r'\d+(?:\.\d+)?', expr):
            x = float(xx)
            if any(A.close(x, steps[u][1]) for u in range(k)) or any(A.close(x, v) for v in qvals): continue
            if not any(A.close(x, l) for l in lits): lits.append(x)
    return lits


class Scorer:
    def __init__(self, q, steps):
        occ = G.qnumbers(q); self.qvals = [v for _, v in occ]
        self.distinct, self.pts = points(self.qvals)
        self.ok = steps is not None
        if not self.ok: return
        ans = []
        for p in self.pts:
            r = B.run_program(steps, inputs={v: p[v] for v in self.distinct if not A.close(p[v], v)})
            ans.append(None if r is None else r[-1])
        self.A = ans if all(a is not None for a in ans) else None
        if self.A is None: self.ok = False; return
        atoms = [[p[v] for p in self.pts] for v in self.distinct] + [[l] * len(self.pts) for l in ref_literals(steps, self.qvals)]
        if INTERMEDIATES:                                   # the reference's own partial results, except the final answer
            runs = [B.run_program(steps, inputs={v: p[v] for v in self.distinct if not A.close(p[v], v)}) for p in self.pts]
            for j in range(len(steps) - 1):
                vec = [r[j] for r in runs]
                if key(vec) is not None and all(key(vec) != key(a) for a in atoms): atoms.append(vec)
        self.n_atoms = len(atoms)
        by = {1: [a for a in atoms]}
        for n in (2, 3):
            by[n] = []
            for l in range(1, n):
                for a in by[l]:
                    for b in by[n - l]:
                        for o in '+-*/':
                            v = op(o, a, b)
                            if v is not None and key(v) is not None: by[n].append(v)
        self.by = by
        self.hash = {}
        for n in (3, 2, 1):
            for v in by[n]: self.hash[key(v)] = n          # min leaves per value vector
        self.ext = {n: list({key(v): v for v in by[n]}.values()) for n in (1, 2)}

    def yvec(self, E):
        def ev(t, p):
            if t[0] == 'q': return p[t[1]] if t[1] in p else next(p[v] for v in p if A.close(v, t[1]))
            if t[0] == 'c': return t[1]
            a, b = ev(t[2], p), ev(t[3], p)
            if a is None or b is None: return None
            if t[1] == '+': return a + b
            if t[1] == '-': return a - b
            if t[1] == '*': return a * b
            return None if b == 0 else a / b
        return [ev(E, p) for p in self.pts]

    def _need(self, cur, budget):
        """Is there S (<= budget leaves) and op with cur op S == A or S op cur == A?"""
        tgt = self.A
        cands = []
        for o, inv in (('+', lambda c, t: t - c), ('*', lambda c, t: None if c == 0 else t / c),
                       ('-a', lambda c, t: c - t), ('-b', lambda c, t: t + c),
                       ('/a', lambda c, t: None if t == 0 else c / t), ('/b', lambda c, t: t * c)):
            s = [inv(c, t) for c, t in zip(cur, tgt)]
            k = key(s)
            if k is not None and self.hash.get(k, 99) <= budget: return True
        return False

    def subkeys(self, E):
        """Value vectors of E's proper subexpressions (and its leaves)."""
        out = set()
        def walk(t, top):
            if not top:
                k = key(self.yvec(t))
                if k is not None: out.add(k)
            if t[0] == 'op': walk(t[2], False); walk(t[3], False)
        walk(E, True)
        return out

    def valid(self, E):
        if not self.ok: return None
        y = self.yvec(E)
        if key(y) is None: return None
        if key(y) == key(self.A): return True
        self.forbid = self.subkeys(E) if NO_UNDO else set()
        if key(self.A) in self.forbid: return False       # the answer is a proper part of the gloss: y = answer + junk
        return self._search(y, BUDGET)

    def _search(self, cur, budget):
        if self._need(cur, budget): return True
        for n in range(1, budget):                        # extend the spine, leaving >= 1 leaf
            for S in self.ext[n]:
                for o in '+-*/':
                    for new in (op(o, cur, S), op(o, S, cur) if o in '-/' else None):
                        if new is None or key(new) is None or key(new) in self.forbid: continue
                        if key(new) == key(self.A) and budget - n >= 0: return True
                        if self._search(new, budget - n): return True
        return False
