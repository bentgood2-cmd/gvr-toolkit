"""C5: does gating the SPEC (relation ablation / reference mutation) detect or localize
spec defects that the toolkit's candidate gate cannot?  (PREREG.md)

Operational definitions (fixed before running):
  candidate gate DETECTS a defect  := gate() ESCALATEs with >= 1 survivor that triage
                                      (vs a 2000-input trusted reference) calls a real gap.
  spec gate LOCALIZES a defect     := relation ablation marks exactly the planted relation
                                      dead (kills no mutant on its own).
  false alarm (correct spec)       := candidate gate real-gap survivor, or any relation marked dead.
"""
import json, random
from collections import Counter
from gvr import MetamorphicVerifier, ReferenceVerifier, gate, triage
from corpus import CORPUS, sites, apply, make_run

def rand_inputs(kind, n, seed=99):
    r = random.Random(seed)
    for _ in range(n):
        if kind == "sort": yield ([r.randint(0, 9) for _ in range(r.randint(0, 7))],)
        if kind == "gcd": yield (r.randint(0, 60), r.randint(0, 60))
        if kind == "clamp": yield tuple(r.randint(-10, 10) for _ in range(3))

WEAK = {"sort": lambda n: ((sorted(a),) for (a,) in rand_inputs("sort", n)),
        "gcd": lambda n: ((a, a) for a, _ in rand_inputs("gcd", n)),
        "clamp": lambda n: ((min(max(x, min(l, h)), max(l, h)), l, h) for x, l, h in rand_inputs("clamp", n))}

REL = {
 "sort": {"sorted": lambda i, o: all(o[j] <= o[j + 1] for j in range(len(o) - 1)),
          "permutation": lambda i, o: Counter(o) == Counter(i[0]),
          "same_length": lambda i, o: len(o) == len(i[0]),
          "VACUOUS_len_nonneg": lambda i, o: len(o) >= 0},
 "gcd":  {"divides_both": lambda i, o: (o == 0 and i == (0, 0)) or (o > 0 and i[0] % o == 0 and i[1] % o == 0),
          "maximal": lambda i, o: not any(i[0] % d == 0 and i[1] % d == 0 for d in range(abs(o) + 1, max(i) + 1)),
          "VACUOUS_is_int": lambda i, o: int(o) == o},
 "clamp": {"in_range": lambda i, o: min(i[1], i[2]) <= o <= max(i[1], i[2]),
           "fixed_inside": lambda i, o: not (min(i[1], i[2]) <= i[0] <= max(i[1], i[2])) or o == i[0],
           "edges": lambda i, o: (i[0] >= min(i[1], i[2]) or o == min(i[1], i[2])) and (i[0] <= max(i[1], i[2]) or o == max(i[1], i[2])),
           "VACUOUS_self_equal": lambda i, o: o == o},
}
CORRECT = {"sort": ["sorted", "permutation"], "gcd": ["divides_both", "maximal"], "clamp": ["in_range", "fixed_inside", "edges"]}
SPECS = {  # name -> (relations, sampler, planted dead relation or None)
 "correct":  lambda f: (CORRECT[f], lambda n: rand_inputs(f, n), None),
 "vacuous":  lambda f: (CORRECT[f][:-1] + [k for k in REL[f] if k.startswith("VACUOUS")], lambda n: rand_inputs(f, n),
                        [k for k in REL[f] if k.startswith("VACUOUS")][0]),
 "weak_sampler": lambda f: (CORRECT[f], WEAK[f], None),
 "weaker_property": lambda f: ({"sort": ["sorted", "same_length"], "gcd": ["divides_both"], "clamp": ["in_range"]}[f],
                               lambda n: rand_inputs(f, n), None),
}
FN = {"sort": "insertion_sort", "gcd": "gcd", "clamp": "clamp"}

def relation_verifier(rels, run, samp, f):
    def make(name):
        def pred(src):                    # crashes/timeouts are charged to "_executes", not to relations
            for inp in samp(200):
                try:
                    o = run(src, inp)
                except Exception:
                    if name == "_executes": return False
                    continue
                if name != "_executes" and not REL[f][name](inp, o): return False
            return True
        return (name, pred)
    return MetamorphicVerifier([make("_executes")] + [make(r) for r in rels])

