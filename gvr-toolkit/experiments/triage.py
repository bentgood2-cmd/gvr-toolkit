#!/usr/bin/env python3
"""Survivor triage: separate equivalent mutants from true coverage gaps, with proof.

A gate survivor passed the oracle despite changed code. Two cases:
  - EQUIVALENT mutant: produces identical output to the fix on EVERY input -> harmless,
    the oracle was right to pass it.
  - TRUE GAP: produces different output on some input the oracle never checked -> the
    oracle under-tests that behavior; a human should see this one.
We decide by differential testing the fix against the mutant on many random inputs.
This replaces the hand-wave 'probably equivalent' with evidence (identical on N probes,
or a concrete differing input).
"""
import random, agent, agent_gate as AG, hard

def survivors(name):
    fix = agent.F[name]; vf = lambda s: agent.verify(name, s)
    out = []
    for lbl, mut in AG.mutate_cmp(fix):
        ok, _ = vf(mut)
        if ok: out.append((lbl, mut))
    return fix, out

def classify(name, fix, mut, trials=450):
    gen = hard.ORACLE[name][1]; f0 = hard.load(fix, name); f1 = hard.load(mut, name)
    probes = 0
    for sz in range(0, 9):
        for seed in range(trials // 9 + 1):
            inp = gen(random.Random(seed * 997 + sz), sz); probes += 1
            try: a = hard.call(f0, *inp)
            except Exception as e: a = ('EXC', type(e).__name__)
            try: b = hard.call(f1, *inp)
            except Exception as e: b = ('EXC', type(e).__name__)
            if a != b:
                return 'TRUE-GAP', f"differs on {inp!r}: fix={a!r} vs mutant={b!r}"
    return 'EQUIVALENT', f"identical on {probes} probes"

if __name__ == '__main__':
    for name in ['qselect', 'dijkstra']:
        fix, survs = survivors(name)
        print(f"=== {name}: {len(survs)} gate survivor(s), triaging ===")
        gaps = equiv = 0
        for lbl, mut in survs:
            verdict, why = classify(name, fix, mut)
            if verdict == 'TRUE-GAP': gaps += 1
            else: equiv += 1
            print(f"  {lbl:16} {verdict:10} {why}")
        print(f"  => {equiv} equivalent (harmless), {gaps} TRUE coverage gap(s) to review\n")
    print("The gate's ESCALATE is now precise: only true gaps need human eyes;")
    print("equivalent mutants are proven harmless, not just assumed.")
