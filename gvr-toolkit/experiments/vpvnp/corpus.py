"""Function corpus + AST mutation engine shared by the C1/C2 and C5 experiments."""
from __future__ import annotations
import ast, itertools, math, random, signal

# ---------------------------------------------------------------- timeouts
class Timeout(Exception):
    pass

def _alarm(signum, frame):
    raise Timeout()

def call_limited(fn, args, limit=0.02):
    old = signal.signal(signal.SIGALRM, _alarm)
    signal.setitimer(signal.ITIMER_REAL, limit)
    try:
        return fn(*args)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)

# ---------------------------------------------------------------- corpus
def _ints(lo, hi, k):
    def s(n, r=None):
        r = random.Random(12345)
        for _ in range(n):
            yield tuple(r.randint(lo, hi) for _ in range(k))
    return s

def _lists(lo, hi, maxlen, extra=False, sort=False):
    def s(n):
        r = random.Random(12345)
        for _ in range(n):
            a = [r.randint(lo, hi) for _ in range(r.randint(0, maxlen))]
            if sort: a.sort()
            yield (a, r.randint(lo - 1, hi + 1)) if extra else (a,)
    return s

def _ref_lb(a, x):
    return next((i for i, v in enumerate(a) if v >= x), len(a))

def _ref_maxsub(a):
    return max([0] + [sum(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1)])

def _ref_inv(a):
    return sum(1 for i in range(len(a)) for j in range(len(a)) if i < j and a[i] > a[j])

def _ref_prime(n):
    return n >= 2 and all(n % d for d in range(2, n))

CORPUS = {
 "lower_bound": ("""
def f(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo
""", _ref_lb, _lists(0, 9, 8, extra=True, sort=True)),
 "gcd": ("""
def f(a, b):
    while b != 0:
        a, b = b, a % b
    return a
""", math.gcd, _ints(0, 60, 2)),
 "is_prime": ("""
def f(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d = d + 1
    return True
""", _ref_prime, _ints(0, 120, 1)),
 "max_subarray": ("""
def f(a):
    best, cur = 0, 0
    for v in a:
        cur = max(0, cur + v)
        best = max(best, cur)
    return best
""", _ref_maxsub, _lists(-6, 6, 8)),
 "insertion_sort": ("""
def f(a):
    a = list(a)
    for i in range(1, len(a)):
        j = i
        while j > 0 and a[j - 1] > a[j]:
            a[j - 1], a[j] = a[j], a[j - 1]
            j = j - 1
    return a
""", sorted, _lists(0, 9, 7)),
 "clamp": ("""
def f(x, lo, hi):
    if lo > hi:
        lo, hi = hi, lo
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x
""", lambda x, lo, hi: min(max(x, min(lo, hi)), max(lo, hi)), _ints(-10, 10, 3)),
 "digit_sum": ("""
def f(n):
    s = 0
    while n > 0:
        s = s + n % 10
        n = n // 10
    return s
""", lambda n: sum(int(c) for c in str(n)), _ints(0, 99999, 1)),
 "fast_pow": ("""
def f(b, e):
    r = 1
    while e > 0:
        if e % 2 == 1:
            r = r * b
        b = b * b
        e = e // 2
    return r
""", lambda b, e: b ** e, lambda n: ((b, abs(e)) for b, e in _ints(-4, 8, 2)(n))),
 "count_inversions": ("""
def f(a):
    c = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            if a[i] > a[j]:
                c = c + 1
    return c
""", _ref_inv, _lists(0, 9, 7)),
 "leap_year": ("""
def f(y):
    if y % 400 == 0:
        return True
    if y % 100 == 0:
        return False
    return y % 4 == 0
""", lambda y: (y % 4 == 0 and y % 100 != 0) or y % 400 == 0, _ints(1, 2500, 1)),
 "median3": ("""
def f(a, b, c):
    if a > b:
        a, b = b, a
    if b > c:
        b, c = c, b
    if a > b:
        a, b = b, a
    return b
""", lambda a, b, c: sorted((a, b, c))[1], _ints(-5, 5, 3)),
 "binom": ("""
def f(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(1, k + 1):
        r = r * (n - k + i) // i
    return r
""", lambda n, k: math.comb(n, k) if 0 <= k <= n else 0, _ints(-2, 12, 2)),
}

# ---------------------------------------------------------------- mutation sites
_CMP = {ast.Lt: (ast.LtE, ast.Gt), ast.LtE: (ast.Lt, ast.GtE), ast.Gt: (ast.GtE, ast.Lt),
        ast.GtE: (ast.Gt, ast.LtE), ast.Eq: (ast.NotEq,), ast.NotEq: (ast.Eq,)}
_BIN = {ast.Add: (ast.Sub,), ast.Sub: (ast.Add,), ast.Mult: (ast.Add,),
        ast.FloorDiv: (ast.Mult,), ast.Mod: (ast.FloorDiv,)}
_BOOL = {ast.And: ast.Or, ast.Or: ast.And}

def sites(src):
    """All first-order mutation sites: (node_index, kind, alt)."""
    out = []
    for i, node in enumerate(ast.walk(ast.parse(src))):
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in _CMP:
            out += [(i, "cmp", a) for a in _CMP[type(node.ops[0])]]
        elif isinstance(node, ast.BinOp) and type(node.op) in _BIN:
            out += [(i, "bin", a) for a in _BIN[type(node.op)]]
        elif isinstance(node, ast.BoolOp):
            out.append((i, "bool", _BOOL[type(node.op)]))
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            out += [(i, "const", node.value + 1), (i, "const", node.value - 1)]
    return out

def apply(src, combo):
    tree = ast.parse(src)
    nodes = list(ast.walk(tree))
    for i, kind, alt in combo:
        n = nodes[i]
        if kind == "cmp": n.ops[0] = alt()
        elif kind in ("bin", "bool"): n.op = alt()
        else: n.value = alt
    return ast.unparse(tree)

def homs(site_list, k):
    """All k-subsets of sites at pairwise-distinct nodes."""
    for c in itertools.combinations(range(len(site_list)), k):
        if len({site_list[j][0] for j in c}) == k:
            yield c

def make_run():
    cache = {}
    def run(src, inp):
        fn = cache.get(src)
        if fn is None:
            ns = {}
            exec(compile(src, "<mut>", "exec"), ns)
            fn = cache[src] = ns["f"]
        args = tuple(list(x) if isinstance(x, list) else x for x in inp)
        return call_limited(fn, args)
    return run
