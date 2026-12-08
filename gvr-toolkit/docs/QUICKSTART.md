# Quickstart

Five minutes from install to running the loop and the gate.

## 1. The repair loop with a reference oracle

The strongest tier: check a candidate against a trusted reference over sampled inputs.

```python
from gvr import ReferenceVerifier, Generator, repair

reference = lambda x: x + 3                 # ground truth
run       = lambda candidate, x: x + candidate
samples   = lambda n: range(n)

class ConstantSearch(Generator):
    label = "brute"
    def propose(self, buggy, counterexample):
        yield from range(-10, 11)

verifier = ReferenceVerifier(reference, run, samples, n=20)
result = repair(buggy=0, generator=ConstantSearch(), verifier=verifier)
print(result.fixed, result.candidate, result.tries)   # True 3 14
print(result.history)
```

## 2. Metamorphic verification (no reference)

When you cannot compute the right answer but you know properties it must satisfy.

```python
from gvr import MetamorphicVerifier

v = MetamorphicVerifier([
    ("non-negative", lambda f: f(2) >= 0),
    ("monotone",     lambda f: f(1) <= f(2)),
])
print(v.check(lambda x: x * x).ok)   # True  (necessary, not sufficient)
print(v.check(lambda x: -x).ok)      # False (violates 'non-negative')
```

## 3. Consensus (detects disagreement, not truth)

```python
from gvr import ConsensusVerifier, MetamorphicVerifier

a = MetamorphicVerifier([("monotone", lambda f: f(1) <= f(2))])
b = MetamorphicVerifier([("even-at-2", lambda f: f(2) % 2 == 0)])
print(ConsensusVerifier([a, b]).check(lambda x: x * x).detail)
```

## 4. The coverage gate: is your verifier strong enough?

Mutate an accepted fix; any mutant the verifier still accepts is behavior it does not
pin. The decision is `AUTO_MERGE`, `ESCALATE`, or `INCONCLUSIVE`.

```python
from gvr import gate, triage, ReferenceVerifier

v = ReferenceVerifier(reference, run, samples, n=20)
mutate = lambda c: [(f"c{d}", c + d) for d in (-1, 1)]   # perturb the constant
g = gate(candidate=3, verifier=v, mutate=mutate)
print(g.decision, g.killed, g.total)                      # AUTO_MERGE 2 2
```

If survivors appear, triage separates equivalent mutants from true gaps:

```python
distinguish = lambda cand, mut: any(run(cand, x) != run(mut, x) for x in range(50))
print(triage(3, g.survivors, distinguish))   # {'equivalent': [...], 'gaps': [...]}
```

## 5. The 0.2.0 instruments

```python
import numpy as np
from gvr import (ReferenceVerifier, MetamorphicVerifier, estimate_strength,
                 probe_invariance, certify_affine, ablate_relations)

v = ReferenceVerifier(lambda x: x + 3, lambda c, x: x + c, lambda n: range(n), n=20)

# Strength over a population, with an exact interval instead of a point estimate
pop = [(f"c{d:+d}", 3 + d) for d in range(-5, 6)]
print(estimate_strength(3, v, pop, n=200, seed=0))   # strength 0.9.. (...), 95% CI [...]

# Which whole-candidate transformations can the verifier not see?
mag = MetamorphicVerifier([("same |f(2)|", lambda c: abs(2 + c) == 5)])
print(probe_invariance(3, mag, [("reflect", lambda c: -c - 4), ("shift", lambda c: c + 1)]).blind_to)
# ['reflect']  -- c = -7 gives f(2) = -5: same magnitude, wrong answer

# Proof that no candidate in the generator's family can pass
xs = range(5)
print(certify_affine([[1] for _ in xs], list(xs), [x + 12 for x in xs], box=10))
# Certificate(status='IMPOSSIBLE', reason='the only solution lies outside the box [-10, 10]', ...)

# Which relations of a spec actually do work?
rels = [("sorted", lambda f: f([3, 1, 2]) == sorted(f([3, 1, 2]))),
        ("len>=0", lambda f: len(f([3, 1, 2])) >= 0)]
rep = ablate_relations(rels, [("rev", lambda a: sorted(a, reverse=True)), ("id", list)])
print(rep.unexercised)   # ['len>=0']
```

## 6. The domain studies

```bash
gvr-demo all              # code_repair, physics, epidemiology, ethics
gvr-demo physics
python -m gvr.cli ethics
```

Each prints its measured results. Read them top to bottom: they are ordered by
decreasing oracle strength, and the loop's honest job changes as the oracle weakens.
See [ARCHITECTURE.md](ARCHITECTURE.md) and [FINDINGS.md](FINDINGS.md).
