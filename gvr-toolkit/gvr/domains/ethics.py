#!/usr/bin/env python3
"""The limit case: generate->verify->repair where there is NO ground truth even in
principle. Object domain: abstract distributive choices (welfare vectors over people),
judged by deliberately caricatured ethical frameworks. This is NOT an attempt to compute
moral truth or to rule on any real issue -- it measures which VERIFICATION STRUCTURES
survive when the reference tier is gone.

Finding (previewed): the reference/differential tier vanishes -- nothing can certify a
moral answer as 'correct'. But two tiers survive with real teeth:
  - METAMORPHIC consistency checks (anonymity, Pareto, transitivity) can REJECT positions
    that violate necessary conditions -- without any ground truth. Necessary, not sufficient.
  - CONSENSUS across frameworks maps robust agreement vs genuine value conflict -- but
    (as in epidemiology) detects disagreement, not truth.
The loop stops being 'find the right answer' and becomes 'eliminate the incoherent and
locate the real dilemmas'. Where frameworks genuinely conflict, no verifier resolves it:
it bottoms out on a human value choice -- the thesis at its most undeniable.
"""
import numpy as np
from itertools import permutations

# welfare vector = outcome for each of N people under one option. scalar frameworks -> a score.
FRAMEWORKS = {
    'utilitarian':   lambda w: float(np.sum(w)),
    'maximin':       lambda w: float(np.min(w)),               # Rawlsian: worst-off
    'prioritarian':  lambda w: float(np.sum(np.sqrt(np.clip(w, 0, None)))),
    'nepotist':      lambda w: float(10 * w[0] + np.sum(w[1:])),  # weights person 0 -> breaks anonymity
    'variance_min':  lambda w: float(-np.var(w)),                 # pure equality -> can break Pareto
}

# ---- METAMORPHIC consistency checks: necessary conditions, no ground truth needed ----
def check_anonymity(score, trials=2000):
    rng = np.random.default_rng(0)
    for _ in range(trials):
        w = rng.integers(0, 20, size=4).astype(float)
        p = rng.permutation(w)
        if not np.isclose(score(w), score(p)):
            return False, (w.tolist(), p.tolist())
    return True, None

def check_pareto(score, trials=4000):
    rng = np.random.default_rng(1)
    for _ in range(trials):
        b = rng.integers(0, 15, size=4).astype(float)
        a = b + rng.integers(0, 4, size=4)      # a >= b componentwise
        if np.any(a > b) and score(a) < score(b) - 1e-9:  # a dominates b but scores worse
            return False, (a.tolist(), b.tolist())
    return True, None

def check_transitivity_majority():
    # majority rule: A beats B if more individuals are better off under A. Condorcet triple:
    opts = {'A': np.array([3, 1, 2.]), 'B': np.array([2, 3, 1.]), 'C': np.array([1, 2, 3.])}
    def beats(x, y):  # strict majority of the 3 people prefer x to y (by own welfare)
        return int(np.sum(opts[x] > opts[y])) > int(np.sum(opts[y] > opts[x]))
    cyc = [(a, b) for a, b in [('A', 'B'), ('B', 'C'), ('C', 'A')] if beats(a, b)]
    return (len(cyc) < 3), cyc  # transitive iff NOT a full 3-cycle

# ---- scenarios for the consensus tier ----
def rank(options, score):
    return sorted(options, key=lambda kv: score(kv[1]), reverse=True)

def run():
    print("== REFERENCE / DIFFERENTIAL tier ==")
    print("   ABSENT. There is no ground-truth moral fact to compare an answer against.")
    print("   Nothing can fill it; this is the structural difference from code/physics/epi.\n")

    print("== METAMORPHIC tier: consistency checks REJECT positions, with no ground truth ==")
    for name, score in FRAMEWORKS.items():
        a_ok, a_ex = check_anonymity(score)
        p_ok, p_ex = check_pareto(score)
        verdict = 'coherent' if (a_ok and p_ok) else 'REJECTED'
        why = [] if a_ok else ['fails anonymity']
        if not p_ok: why.append('fails Pareto')
        print(f"   {name:13}: {verdict:9} {('(' + ', '.join(why) + ')') if why else ''}")
    t_ok, cyc = check_transitivity_majority()
    print(f"   {'majority_rule':13}: {'coherent' if t_ok else 'REJECTED'} "
          f"{'' if t_ok else '(intransitive: ' + '>'.join(c[0] for c in cyc) + '>A  Condorcet cycle)'}")
    print("   -> metamorphic checks have real teeth: they rule OUT the incoherent. But passing")
    print("      them is necessary, not sufficient -- several incompatible frameworks all pass.\n")

    coherent = ['utilitarian', 'maximin', 'prioritarian']  # the ones that passed
    print("== CONSENSUS tier (among coherent frameworks): maps robust vs contested ==")
    easy = [('X', np.array([5, 5, 5, 5.])), ('Y', np.array([6, 6, 6, 6.]))]      # Y Pareto-dominates X
    print("   scenario 1 (one option dominates):")
    tops = {f: rank(easy, FRAMEWORKS[f])[0][0] for f in coherent}
    print(f"      top choice by framework: {tops}  -> {'UNANIMOUS (robust)' if len(set(tops.values()))==1 else 'split'}")
    tradeoff = [('Hi-total', np.array([20, 20, 20, 0.])), ('Equal', np.array([11, 11, 11, 11.]))]
    print("   scenario 2 (more total vs more equal):")
    tops2 = {f: rank(tradeoff, FRAMEWORKS[f])[0][0] for f in coherent}
    print(f"      top choice by framework: {tops2}  -> {'unanimous' if len(set(tops2.values()))==1 else 'SPLIT (genuine value conflict)'}")
    print("   -> consensus flags scenario 2 as a real dilemma. It cannot resolve it; no verifier can.\n")

    print("== GOODHART: optimizing ONE proxy hard diverges from the others ==")
    # the option a pure utilitarian most favors among a menu, vs what maximin says of it
    menu = [('balanced', np.array([10, 10, 10, 10.])),
            ('sacrifice', np.array([30, 30, 30, 0.]))]  # higher total, one person at 0
    u_top = rank(menu, FRAMEWORKS['utilitarian'])[0]
    print(f"   utilitarian's pick: '{u_top[0]}' (total {FRAMEWORKS['utilitarian'](u_top[1]):.0f})")
    print(f"   maximin's score of that same pick: {FRAMEWORKS['maximin'](u_top[1]):.0f} "
          f"(worst-off person), vs {FRAMEWORKS['maximin'](menu[0][1]):.0f} for 'balanced'")
    print("   -> pushing one proxy to its optimum produces what another coherent framework")
    print("      flags as its worst outcome. Single-oracle optimization = the misspecification")
    print("      danger from epidemiology, now as a value failure. Consensus is the only guard,")
    print("      and even it only locates the conflict -- the choice is a human's to make.")


if __name__ == '__main__':
    run()
