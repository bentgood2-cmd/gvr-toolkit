#!/usr/bin/env python3
"""Fixes for rung 3 Part A, verified by the metamorphic oracles (no reference)."""
from rung3 import evaluate, verify_the_verifier

FIX = {
# decoder read a single digit; a run length >= 10 broke it. Parse the full integer.
'rle': '''
def encode(s):
    if not s: return ""
    out=[]; prev=s[0]; cnt=1
    for ch in s[1:]:
        if ch==prev: cnt+=1
        else: out.append(prev+str(cnt)); prev=ch; cnt=1
    out.append(prev+str(cnt)); return "".join(out)
def decode(s):
    out=[]; i=0
    while i<len(s):
        ch=s[i]; i+=1; j=i
        while j<len(s) and s[j].isdigit(): j+=1
        out.append(ch*int(s[i:j])); i=j
    return "".join(out)
''',
# E[x^2]-E[x]^2 loses all precision when the mean is large. Two-pass: subtract the
# mean first, so the shift cancels exactly and no large-magnitude subtraction occurs.
'variance': '''
def variance(xs):
    n=len(xs); m=sum(xs)/n
    return sum((x-m)*(x-m) for x in xs)/n
''',
# Floyd-Warshall only works if k (the allowed intermediate) is the OUTERMOST loop,
# so each round lets all pairs use one more intermediate. k innermost under-propagates.
'all_dist': '''
def all_dist(n, edges):
    INF=float("inf")
    D=[[INF]*n for _ in range(n)]
    for i in range(n): D[i][i]=0
    for u,v,w in edges:
        D[u][v]=min(D[u][v],w); D[v][u]=min(D[v][u],w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if D[i][k]+D[k][j]<D[i][j]: D[i][j]=D[i][k]+D[k][j]
    return D
''',
}

if __name__ == '__main__':
    print("=== PART A: after repair, same metamorphic oracles ===")
    n_ok = 0
    for name, ok, detail in evaluate(FIX):
        print(f"  {'PASS' if ok else 'FAIL'}  {name:9} {detail}"); n_ok += ok
    print(f"\n  {n_ok}/{len(FIX)} fixed and verified metamorphically (no reference used)")
    print("\n=== PART B: verifying the verifier (fixed input generator) ===")
    verdict, faulty = verify_the_verifier()
    for o, r in verdict.items():
        print(f"  oracle {o:15} rejects {r}/2 known-correct impls" + ("   <- FAULTY VERIFIER" if r else ""))
    print(f"  --> auto-flagged faulty oracle(s): {faulty}")
