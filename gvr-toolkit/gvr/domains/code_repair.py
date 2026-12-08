"""Code-repair domain: the core API on a concrete buggy function.

Demonstrates generate -> verify -> repair where the oracle is a trusted reference
(differential testing). The generator is a blind single-operator AST mutator; the
verifier is a ReferenceVerifier against a correct implementation. Also shows the
coverage gate + triage. The full research benchmark (13 languages, QuixBugs, the
three difficulty rungs, the more-itertools contribution) lives under ``experiments/``.
"""
from __future__ import annotations
import ast, random, signal
from ..core import Generator, ReferenceVerifier, repair
from ..gate import gate, triage


class _Timeout(Exception):
    pass


def _call_with_timeout(fn, args, limit=0.5):
    """Run fn(*args) under a wall-clock limit; a mutant that infinite-loops raises
    _Timeout, which the verifier treats as a failed verification (not a hang)."""
    def _handler(signum, frame):
        raise _Timeout()
    old = signal.signal(signal.SIGALRM, _handler)
    signal.setitimer(signal.ITIMER_REAL, limit)
    try:
        return fn(*args)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)

# A buggy "lower_bound": returns first index i with a[i] >= x, else len(a).
BUGGY = """
def lower_bound(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1          # BUG: should be hi = mid
    return lo
"""

def reference(inp):
    a, x = inp
    for i, v in enumerate(a):
        if v >= x:
            return i
    return len(a)

def run_candidate(src, inp):
    ns = {}
    exec(src, ns)
    a, x = inp
    return _call_with_timeout(ns["lower_bound"], (list(a), x), 0.5)

def sample_inputs(n):
    r = random.Random(0)
    for _ in range(n):
        a = sorted(r.randint(0, 6) for _ in range(r.randint(0, 6)))
        yield (a, r.randint(0, 7))

_OPS = ["<=", ">=", "==", "!=", "<", ">"]
_PLUS = {"+ 1": "- 1", "- 1": "+ 1", "+1": "-1", "-1": "+1"}

class MutationGenerator(Generator):
    """Blind single-token mutations: comparison operators and +1/-1 offsets."""
    label = "blind-mutation"

    def propose(self, buggy, counterexample):
        import re
        lines = buggy.split("\n")
        # comparison operator swaps
        pat = re.compile(r"(?<= )(<=|>=|==|!=|<|>)(?= )")
        for i, line in enumerate(lines):
            for m in pat.finditer(line):
                for alt in _OPS:
                    if alt != m.group(0):
                        v = lines[:]; v[i] = line[:m.start()] + alt + line[m.end():]
                        yield "\n".join(v)
        # +1 / -1 flips AND deletions (the lower_bound fix is 'mid - 1' -> 'mid')
        for i, line in enumerate(lines):
            for tok in (" + 1", " - 1"):
                if tok in line:
                    flip = " - 1" if tok == " + 1" else " + 1"
                    v = lines[:]; v[i] = line.replace(tok, flip, 1)
                    yield "\n".join(v)                      # flip
                    v2 = lines[:]; v2[i] = line.replace(tok, "", 1)
                    yield "\n".join(v2)                     # delete


def run():
    print("== code_repair: fix a buggy lower_bound via generate -> verify -> repair ==")
    verifier = ReferenceVerifier(reference, run_candidate, sample_inputs, n=300)
    base = verifier.check(BUGGY)
    print(f"   baseline: {'PASS' if base.ok else 'FAIL'} ({base.detail})")
    res = repair(BUGGY, MutationGenerator(), verifier)
    print(f"   repair: fixed={res.fixed} in {res.tries} tries -> {res.detail}")
    if not res.fixed:
        print("   (generator could not express the fix)"); return

    # coverage gate on the accepted fix, using the same mutator
    fixed = res.candidate
    mut = lambda c: ((lbl, m) for lbl, m in
                     ((f"mut{i}", s) for i, s in enumerate(MutationGenerator().propose(c, None))))
    g = gate(fixed, verifier, mut)
    print(f"   coverage gate: {g.decision}  (killed {g.killed}/{g.total}, "
          f"{len(g.survivors)} survivors)")

    def distinguish(cand, mutant):
        for inp in sample_inputs(500):
            try:
                if run_candidate(cand, inp) != run_candidate(mutant, inp):
                    return True
            except Exception:
                return True
        return False
    t = triage(fixed, g.survivors, distinguish)
    print(f"   triage of survivors: {len(t['gaps'])} real gaps, "
          f"{len(t['equivalent'])} equivalent mutants")


if __name__ == "__main__":
    run()
