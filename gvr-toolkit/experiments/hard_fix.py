#!/usr/bin/env python3
"""My fixes (Claude as the code model) for the hard benchmark, verified by the
same differential/property oracle. One entry per bug; root-cause diagnosis in
the comment, minimal change in the code."""
from hard import evaluate

FIX = {
# visited[] was set at RELAX time, so the first (longer) path to a node froze its
# distance and the real shortest path, popped later, was skipped. Only the POP
# should finalize a node; relaxing just pushes a better tentative distance.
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
            if d+w<dist[v]:
                dist[v]=d+w
                heapq.heappush(pq,(dist[v],v))
    return dist
''',
# Kahn's: a neighbour was enqueued on every edge removal, so nodes were processed
# before all their prerequisites (and more than once). Enqueue only when indegree
# reaches 0.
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
            if indeg[v]==0: q.append(v)
    return order
''',
# get() returned the value but didn't refresh recency, so reads didn't protect an
# entry from eviction -> eviction order diverged from true LRU. Move to end on hit.
'lru': '''
from collections import OrderedDict
def lru(cap, ops):
    d=OrderedDict(); out=[]
    for op in ops:
        if op[0]=="get":
            k=op[1]
            if k in d: d.move_to_end(k); out.append(d[k])
            else: out.append(-1)
        else:
            _,k,v=op
            if k in d: d[k]=v; d.move_to_end(k)
            else:
                d[k]=v
                if len(d)>cap: d.popitem(last=False)
    return out
''',
# Merge used a strict "a < prev_end", so touching intervals ([6,6],[6,8]) were kept
# separate. For closed intervals, a start equal to the running end still overlaps.
'merge': '''
def merge(intervals):
    if not intervals: return []
    s=sorted(intervals); res=[list(s[0])]
    for a,b in s[1:]:
        if a <= res[-1][1]:
            res[-1][1]=max(res[-1][1],b)
        else:
            res.append([a,b])
    return [tuple(x) for x in res]
''',
# lower_bound invariant: hi must stay the first index that could be the answer.
# "hi=mid-1" discarded a valid candidate (a[mid] >= x) -> answer overshot. hi=mid.
'lower_bound': '''
def lower_bound(a, x):
    lo,hi=0,len(a)
    while lo<hi:
        mid=(lo+hi)//2
        if a[mid]<x: lo=mid+1
        else: hi=mid
    return lo
''',
# Edit-distance transition dropped the substitution/match-diagonal term, so a
# 1-cost substitution was replaced by delete+insert (cost 2). Restore dp[i-1][j-1].
'edit': '''
def edit(s,t):
    m,n=len(s),len(t)
    dp=[[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0]=i
    for j in range(n+1): dp[0][j]=j
    for i in range(1,m+1):
        for j in range(1,n+1):
            cost=0 if s[i-1]==t[j-1] else 1
            dp[i][j]=min(dp[i-1][j]+1, dp[i][j-1]+1, dp[i-1][j-1]+cost)
    return dp[m][n]
''',
# Quickselect narrowed with "lo=idx" when idx<k, so when idx stuck at lo it never
# advanced -> infinite loop. The pivot's slot idx is settled; search idx+1..hi.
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
        elif idx<k: lo=idx+1
        else: hi=idx-1
    return a[lo]
''',
# find() returned the immediate parent only, so connectivity across a chain of
# unions was wrong. Follow parents to the root (with path compression).
'connected': '''
def connected(n, ops):
    par=list(range(n))
    def find(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    out=[]
    for op in ops:
        if op[0]=="union":
            _,a,b=op; par[find(a)]=find(b)
        else:
            _,a,b=op; out.append(find(a)==find(b))
    return out
''',
}

if __name__ == '__main__':
    print("=== AFTER repair (Claude as code model), same strong oracle ===")
    n_ok = 0
    for name, ok, detail in evaluate(FIX):
        print(f"  {'PASS' if ok else 'FAIL'}  {name:12} {detail}")
        n_ok += ok
    print(f"\n{n_ok}/{len(FIX)} fixed and verified against randomized differential/property oracle")
