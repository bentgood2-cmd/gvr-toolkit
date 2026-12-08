#!/usr/bin/env python3
"""Harder repair benchmark: subtle algorithmic bugs, strong oracles.

Each problem ships a BUGGY implementation and an oracle that is hard to overfit:
differential testing against an independent reference (or an invariant/property
check) over many randomized inputs, smallest-first so the first failure is a
minimal counterexample. Candidate calls run under a timeout, so a fix that hangs
counts as a failure. This is the ceiling-setting test: the generator (the code
model) has to actually reason about the algorithm; the oracle grounds it.
"""
import random, signal, itertools
from collections import deque, OrderedDict

class Timeout(Exception): pass
def _alarm(s, f): raise Timeout()
def call(fn, *a, limit=2.0):
    signal.signal(signal.SIGALRM, _alarm); signal.setitimer(signal.ITIMER_REAL, limit)
    try: return fn(*a)
    finally: signal.setitimer(signal.ITIMER_REAL, 0)

# ---------- independent references (slow but correct) ----------
def ref_dijkstra(n, edges, src):
    INF = float('inf'); dist = [INF] * n; dist[src] = 0           # Bellman-Ford
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] + w < dist[v]: dist[v] = dist[u] + w
    return dist
def ref_lru(cap, ops):
    d = OrderedDict(); out = []
    for op in ops:
        if op[0] == 'get':
            k = op[1]
            if k in d: d.move_to_end(k); out.append(d[k])
            else: out.append(-1)
        else:
            _, k, v = op
            if k in d: d[k] = v; d.move_to_end(k)
            else:
                d[k] = v
                if len(d) > cap: d.popitem(last=False)
    return out
def ref_merge(iv):
    if not iv: return []
    s = sorted(iv); res = [list(s[0])]
    for a, b in s[1:]:
        if a <= res[-1][1]: res[-1][1] = max(res[-1][1], b)
        else: res.append([a, b])
    return [tuple(x) for x in res]
def ref_lb(a, x):
    for i, v in enumerate(a):
        if v >= x: return i
    return len(a)
def ref_edit(s, t):
    from functools import lru_cache
    @lru_cache(None)
    def e(i, j):
        if i == 0: return j
        if j == 0: return i
        return min(e(i - 1, j) + 1, e(i, j - 1) + 1, e(i - 1, j - 1) + (s[i - 1] != t[j - 1]))
    return e(len(s), len(t))
def ref_qselect(a, k): return sorted(a)[k]
def ref_connected(n, ops):
    par = list(range(n))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    out = []
    for op in ops:
        if op[0] == 'union': par[f(op[1])] = f(op[2])
        else: out.append(f(op[1]) == f(op[2]))
    return out

# ---------- buggy sources (what the agent is handed) ----------
BUGGY = {
'dijkstra': '''
import heapq
def dijkstra(n, edges, src):
    adj=[[] for _ in range(n)]
    for u,v,w in edges: adj[u].append((v,w))
    INF=float("inf"); dist=[INF]*n; dist[src]=0
    pq=[(0,src)]; visited=[False]*n
    while pq:
        d,u=heapq.heappop(pq)
        if visited[u]: continue
        visited[u]=True
        for v,w in adj[u]:
            if not visited[v] and d+w<dist[v]:
                dist[v]=d+w
                visited[v]=True
                heapq.heappush(pq,(dist[v],v))
    return dist
''',
'topo': '''
from collections import deque
def topo(n, edges):
    adj=[[] for _ in range(n)]; indeg=[0]*n
    for u,v in edges: adj[u].append(v); indeg[v]+=1
    q=deque([i for i in range(n) if indeg[i]==0]); order=[]
    while q:
        u=q.popleft(); order.append(u)
        for v in adj[u]:
            indeg[v]-=1
            q.append(v)
    return order
''',
'lru': '''
from collections import OrderedDict
def lru(cap, ops):
    d=OrderedDict(); out=[]
    for op in ops:
        if op[0]=="get":
            k=op[1]
            if k in d: out.append(d[k])
            else: out.append(-1)
        else:
            _,k,v=op
            if k in d: d[k]=v; d.move_to_end(k)
            else:
                d[k]=v
                if len(d)>cap: d.popitem(last=False)
    return out
''',
'merge': '''
def merge(intervals):
    if not intervals: return []
    s=sorted(intervals); res=[list(s[0])]
    for a,b in s[1:]:
        if a < res[-1][1]:
            res[-1][1]=max(res[-1][1],b)
        else:
            res.append([a,b])
    return [tuple(x) for x in res]
''',
'lower_bound': '''
def lower_bound(a, x):
    lo,hi=0,len(a)
    while lo<hi:
        mid=(lo+hi)//2
        if a[mid]<x: lo=mid+1
        else: hi=mid-1
    return lo
''',
'edit': '''
def edit(s,t):
    m,n=len(s),len(t)
    dp=[[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0]=i
    for j in range(n+1): dp[0][j]=j
    for i in range(1,m+1):
        for j in range(1,n+1):
            if s[i-1]==t[j-1]: dp[i][j]=dp[i-1][j-1]
            else: dp[i][j]=1+min(dp[i-1][j], dp[i][j-1])
    return dp[m][n]
''',
'qselect': '''
import random
def qselect(a, k):
    a=list(a)
    def part(lo,hi,p):
        pv=a[p]; a[p],a[hi]=a[hi],a[p]; store=lo
        for i in range(lo,hi):
            if a[i]<pv:
                a[store],a[i]=a[i],a[store]; store+=1
        a[hi],a[store]=a[store],a[hi]; return store
    lo,hi=0,len(a)-1; random.seed(0)
    while lo<hi:
        p=random.randint(lo,hi); idx=part(lo,hi,p)
        if idx==k: return a[idx]
        elif idx<k: lo=idx
        else: hi=idx-1
    return a[lo]
''',
'connected': '''
def connected(n, ops):
    par=list(range(n))
    def find(x): return par[x]
    out=[]
    for op in ops:
        if op[0]=="union":
            _,a,b=op; par[find(a)]=find(b)
        else:
            _,a,b=op; out.append(find(a)==find(b))
    return out
''',
}

# ---------- input generators (size-parameterized) ----------
def g_graph(r, sz, weighted=True):
    n = 2 + sz; perm = list(range(n)); r.shuffle(perm); edges = []
    for i in range(n):
        for j in range(i + 1, n):
            if r.random() < 0.5:
                u, v = perm[i], perm[j]
                edges.append((u, v, r.randint(0, 5)) if weighted else (u, v))
    return n, edges
def g_lru(r, sz):
    cap = r.randint(1, 3); ops = []
    for _ in range(sz + 3):
        k = r.randint(0, 4)
        ops.append(('get', k) if r.random() < 0.4 else ('put', k, r.randint(0, 9)))
    return cap, ops
def g_intervals(r, sz):
    iv = []
    for _ in range(sz + 2):
        a = r.randint(0, 8); b = a + r.randint(0, 4); iv.append((a, b))
    return (iv,)
def g_sorted(r, sz):
    a = sorted(r.randint(0, 6) for _ in range(sz + 2)); return a, r.randint(0, 7)
def g_strings(r, sz):
    al = 'abc'; L = lambda: ''.join(r.choice(al) for _ in range(r.randint(0, sz + 2)))
    return L(), L()
def g_select(r, sz):
    a = [r.randint(0, 6) for _ in range(sz + 2)]; return a, r.randint(0, len(a) - 1)
def g_uf(r, sz):
    n = 3 + sz; ops = []
    for _ in range(sz + 4):
        a, b = r.randint(0, n - 1), r.randint(0, n - 1)
        ops.append(('union', a, b) if r.random() < 0.6 else ('query', a, b))
    return n, ops

# ---------- per-problem oracle: (check, generator, needs src-fn name) ----------
def chk_diff(ref):
    return lambda inp, out: out == ref(*inp)
def chk_topo(inp, out):
    n, edges = inp
    if sorted(out) != list(range(n)): return False      # must be a permutation
    pos = {x: i for i, x in enumerate(out)}
    return all(pos[u] < pos[v] for u, v in edges)        # every edge respected

ORACLE = {
    'dijkstra':    (chk_diff(ref_dijkstra),   lambda r, s: (lambda ne: (ne[0], ne[1], 0))(g_graph(r, s, True))),
    'topo':        (chk_topo,                 lambda r, s: g_graph(r, s, False)),
    'lru':         (chk_diff(ref_lru),        g_lru),
    'merge':       (chk_diff(ref_merge),      g_intervals),
    'lower_bound': (chk_diff(ref_lb),         g_sorted),
    'edit':        (chk_diff(ref_edit),       g_strings),
    'qselect':     (chk_diff(ref_qselect),    g_select),
    'connected':   (chk_diff(ref_connected),  g_uf),
}

def load(src, name):
    ns = {}; exec(src, ns); return ns[name]

def oracle(fn, name, trials_per_size=40, max_size=8):
    check, gen = ORACLE[name]
    for sz in range(0, max_size + 1):                    # smallest first -> minimal CE
        for seed in range(trials_per_size):
            r = random.Random(seed * 1000 + sz)
            inp = gen(r, sz)
            try: out = call(fn, *inp)
            except Timeout: return False, f"HANG on {inp!r}"
            except Exception as e: return False, f"{type(e).__name__} on {inp!r}: {e}"
            try: ok = check(inp, out)
            except Exception as e: return False, f"check error on {inp!r}: {e}"
            if not ok: return False, f"wrong on {inp!r} -> {out!r}"
    return True, f"passed {trials_per_size * (max_size + 1)} randomized inputs"

def evaluate(sources):
    rows = []
    for name in BUGGY:
        src = sources.get(name, BUGGY[name])
        try:
            fn = load(src, name); ok, detail = oracle(fn, name)
        except Exception as e:
            ok, detail = False, f"load/exec error: {e}"
        rows.append((name, ok, detail))
    return rows

if __name__ == '__main__':
    print("=== BUGGY baseline (strong oracle) ===")
    for name, ok, detail in evaluate({}):
        print(f"  {'PASS' if ok else 'FAIL'}  {name:12} {detail}")
