#!/usr/bin/env python3
"""Rung 3: no reference oracle is possible, and the oracle itself may be wrong.

Part A - METAMORPHIC oracles. For each function there is no cheap independent
reference (or writing one is the same work as the function). So we verify
relations the correct output MUST satisfy, under input transformations:
  rle      : decode(encode(x)) == x                 (round-trip identity)
  variance : var(x) == var(x + C)                   (shift-invariance; no true value used)
  all_dist : D[i][j]==D[j][i] and D[i][j] <= D[i][k]+D[k][j]   (metric axioms)

Part B - VERIFYING THE VERIFIER. Oracles have bugs too. Given several independent
oracles for one property, the one that rejects known-correct implementations is
itself the faulty verifier. Caught by disagreement, the same way we catch buggy code.
"""
import random

# ================= PART A =================
BUGGY = {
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
        ch=s[i]; cnt=int(s[i+1])   # BUG: reads ONE digit; runs >=10 are truncated/misparsed
        out.append(ch*cnt); i+=2
    return "".join(out)
''',
'variance': '''
def variance(xs):
    n=len(xs); m=sum(xs)/n
    return sum(x*x for x in xs)/n - m*m    # BUG: E[x^2]-E[x]^2 cancels catastrophically
''',
'all_dist': '''
def all_dist(n, edges):
    INF=float("inf")
    D=[[INF]*n for _ in range(n)]
    for i in range(n): D[i][i]=0
    for u,v,w in edges:
        D[u][v]=min(D[u][v],w); D[v][u]=min(D[v][u],w)
    for i in range(n):
        for j in range(n):
            for k in range(n):                 # BUG: k must be the OUTERMOST loop
                if D[i][k]+D[k][j]<D[i][j]: D[i][j]=D[i][k]+D[k][j]
    return D
''',
}

def load(src):
    ns = {}; exec(src, ns); return ns

def o_rle(ns, max_size=10):
    enc, dec = ns['encode'], ns['decode']
    for sz in range(max_size + 1):
        for seed in range(30):
            r = random.Random(seed * 100 + sz)
            s = ''.join(r.choice('ab') * r.randint(1, 13) for _ in range(sz))  # long runs on purpose
            if dec(enc(s)) != s:
                return False, f"round-trip broke on run-heavy input len={len(s)} (e.g. count>=10)"
    return True, "round-trip identity held over 330 inputs"

def o_variance(ns, C=1e8, tol=1e-6):
    var = ns['variance']
    for seed in range(300):
        r = random.Random(seed)
        xs = [r.randint(-5, 5) for _ in range(r.randint(2, 12))]
        v1 = var(xs); v2 = var([x + C for x in xs])          # shift must not change variance
        if abs(v1 - v2) > tol * (1 + abs(v1)):
            return False, f"shift-invariance violated: var={v1:.6g} but var(x+{C:g})={v2:.6g}"
    return True, "shift-invariance held (var stable under +1e8) over 300 inputs"

def o_all_dist(ns):
    all_dist = ns['all_dist']
    for sz in range(2, 8):
        for seed in range(40):
            r = random.Random(seed * 50 + sz); n = sz; edges = []
            for u in range(n):
                for v in range(u + 1, n):
                    if r.random() < 0.6: edges.append((u, v, r.randint(1, 6)))
            D = all_dist(n, edges)
            for i in range(n):
                if D[i][i] != 0: return False, f"D[i][i]!=0 (n={n})"
                for j in range(n):
                    if D[i][j] != D[j][i]: return False, f"asymmetry D[{i}][{j}] (n={n})"
                    for k in range(n):
                        if D[i][k] + D[k][j] < D[i][j] - 1e-9:
                            return False, f"triangle inequality violated via {k}: D[{i}][{j}]={D[i][j]} > {D[i][k]}+{D[k][j]} (n={n})"
    return True, "metric axioms held (symmetry + triangle) over random graphs"

OA = {'rle': o_rle, 'variance': o_variance, 'all_dist': o_all_dist}
def evaluate(sources):
    rows = []
    for name in BUGGY:
        try: ok, detail = OA[name](load(sources.get(name, BUGGY[name])))
        except Exception as e: ok, detail = False, f"error: {type(e).__name__}: {e}"
        rows.append((name, ok, detail))
    return rows

# ================= PART B: verifying the verifier =================
def verify_the_verifier():
    import statistics
    def truth_stats(xs): return statistics.median(xs)
    def truth_sort(xs):
        s = sorted(xs); n = len(s)
        return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    def buggy_truth(xs):                       # a FAULTY reference: wrong on even-length lists
        s = sorted(xs); return s[len(s) // 2]
    # three oracles, each "does candidate match my notion of truth?"
    oracles = {'ref_statistics': truth_stats, 'ref_sort': truth_sort, 'ref_buggy': buggy_truth}
    # pool of INDEPENDENT known-correct implementations of the function under test
    known_correct = {'impl_A': truth_stats, 'impl_B': truth_sort}
    def mk(s):
        r = random.Random(s); return [r.randint(0, 9) for _ in range(r.choice([2, 3, 4, 5]))]
    inputs = [mk(s) for s in range(200)]
    # A correct verifier must ACCEPT every known-correct implementation.
    verdict = {}
    for oname, truth in oracles.items():
        rejects = sum(any(impl(x) != truth(x) for x in inputs) for impl in known_correct.values())
        verdict[oname] = rejects
    faulty = [o for o, r in verdict.items() if r > 0]
    return verdict, faulty

if __name__ == '__main__':
    print("=== PART A: metamorphic oracles, BUGGY baseline ===")
    for name, ok, detail in evaluate({}):
        print(f"  {'PASS' if ok else 'FAIL'}  {name:9} {detail}")
    print("\n=== PART B: verifying the verifier ===")
    verdict, faulty = verify_the_verifier()
    for o, r in verdict.items():
        print(f"  oracle {o:15} rejects {r}/2 known-correct impls" + ("   <- FAULTY VERIFIER" if r else ""))
    print(f"  --> auto-flagged faulty oracle(s): {faulty}  (they reject code we know is correct)")
