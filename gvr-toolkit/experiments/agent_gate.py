#!/usr/bin/env python3
"""Final integration: the coverage gate as a post-fix stage in the repair agent,
and generalized to run against ANY oracle (not just pytest).

Pipeline per bug:  verify(buggy) fails  ->  generate fix  ->  verify(fix) passes
                   ->  GATE: mutate the fix, re-run the oracle; survivors = behavior
                       the oracle doesn't pin  ->  AUTO-MERGE (none) or ESCALATE.

Because the gate re-runs the tier's own oracle, the mutation score is a direct,
quantitative measure of VERIFIER STRENGTH -- the thing this whole thread kept
saying was the real bottleneck. Demonstrated by scoring one correct fix under a
strong (differential, randomized) oracle vs a weak (2 fixed cases) oracle.
"""
import tokenize, io, agent  # agent.py exposes REG, F, verify(name, src)

_CMP = ['<=', '>=', '==', '!=', '<', '>']

def mutate_cmp(src):
    """Tokenizer-based: find real comparison OP tokens regardless of spacing
    (catches `idx<k` as well as `a < b`), replace one at a time."""
    lines = src.split('\n'); out = []
    try: toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    except tokenize.TokenError: return out
    for t in toks:
        if t.type == tokenize.OP and t.string in _CMP and t.start[0] == t.end[0]:
            r, c1, c2 = t.start[0] - 1, t.start[1], t.end[1]
            for alt in _CMP:
                if alt != t.string:
                    v = lines[:]; v[r] = v[r][:c1] + alt + v[r][c2:]
                    out.append((f"{t.string}->{alt}@L{r+1}", '\n'.join(v)))
    return out

def gate(src, verify_fn):
    """Mutate src's comparisons, re-run verify_fn. Returns (killed, survivors)."""
    killed, survivors = 0, []
    for lbl, mut in mutate_cmp(src):
        ok, _ = verify_fn(mut)
        if ok: survivors.append(lbl)     # oracle still happy with a changed program
        else: killed += 1
    return killed, survivors

def pipeline(name, verify_fn, gate_fn=None):
    gate_fn = gate_fn or verify_fn
    buggy = agent.REG[name][1]
    ok, _ = verify_fn(buggy)
    assert not ok, "bug should reproduce"
    fix = agent.F[name]
    ok, _ = verify_fn(fix)
    if not ok: return dict(name=name, stage='REJECT', why='fix fails correctness oracle')
    k, surv = gate(fix, gate_fn)
    total = k + len(surv)
    if total == 0: decision = 'INCONCLUSIVE'          # gate generated no mutants -> tested nothing
    elif surv: decision = 'ESCALATE'
    else: decision = 'AUTO-MERGE'
    return dict(name=name, stage=decision, killed=k, total=total, survivors=surv)

# a deliberately weak oracle for `merge`: only two fixed cases
def weak_merge(src):
    ns = {}
    try: exec(src, ns); f = ns['merge']
    except Exception as e: return False, str(e)
    try:
        return (f([(1, 3), (2, 4)]) == [(1, 4)] and f([]) == []), 'weak 2-case'
    except Exception as e:
        return False, str(e)

if __name__ == '__main__':
    strong = lambda name: (lambda s: agent.verify(name, s))
    print("=== pipeline over the corpus (strong tier oracles) ===")
    for name in ['merge', 'qselect', 'dijkstra']:
        r = pipeline(name, strong(name))
        print(f"  {name:9} verify=PASS  gate: killed {r['killed']}/{r['total']}"
              f"  survivors={r['survivors']}  -> {r['stage']}")

    print("\n=== the gate MEASURES oracle strength: same `merge` fix, two oracles ===")
    ks, ss = gate(agent.F['merge'], lambda s: agent.verify('merge', s))
    kw, sw = gate(agent.F['merge'], weak_merge)
    print(f"  strong differential (360 random inputs): killed {ks}/{ks+len(ss)}  survivors={ss}  -> "
          + ('AUTO-MERGE' if not ss else 'ESCALATE'))
    print(f"  weak 2-fixed-cases:                      killed {kw}/{kw+len(sw)}  survivors={sw}  -> "
          + ('AUTO-MERGE' if not sw else 'ESCALATE'))
    print("\n  -> identical fix; the weak oracle lets mutants survive. Mutation score IS")
    print("     the verifier-strength metric. The gate turns 'is the oracle good enough?'")
    print("     from a judgment call into a number the agent can act on.")
