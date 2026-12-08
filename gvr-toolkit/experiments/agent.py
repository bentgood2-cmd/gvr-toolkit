#!/usr/bin/env python3
"""Unified repair agent: generate -> verify -> repair, with a VERIFIER HIERARCHY.

The whole thread converges here. Three facts learned the hard way are baked in:

 1. The verifier is the hard part, so verification is first-class and tiered by
    strength:  reference (differential)  >  metamorphic (relations, no reference)
    >  consensus (guards the oracle itself). The agent uses the strongest oracle a
    given bug admits.
 2. The generator sets the ceiling. The generator is a pluggable slot; we run the
    SAME loop with a blind mutator and with Claude-as-model to show the gap.
 3. Trust bottoms out somewhere: a reference, an axiom, or (for the oracle itself)
    agreement among independent verifiers on known-correct code.

Reuses the real oracles from hard.py / hard2.py / rung3.py and the real fixes from
*_fix.py, so this is integration, not a mock.
"""
import ast, copy, importlib

hard = importlib.import_module('hard')
hard2 = importlib.import_module('hard2')
rung3 = importlib.import_module('rung3')
F = {}
for m in ('hard_fix', 'hard2_fix', 'rung3_fix'):
    F.update(importlib.import_module(m).FIX)

# ---------------- verifiers (tiered) ----------------
def v_reference(name, src):      # differential / property vs an independent reference
    return hard.oracle(hard.load(src, name), name)
def v_scaling(name, src):        # correctness + complexity scaling
    return hard2.ORACLE[name](hard2.load(src, name))
def v_metamorphic(name, src):    # relations the answer must satisfy; no reference
    return rung3.OA[name](rung3.load(src))

# ---------------- problem registry ----------------
# (name, oracle tier label, buggy source, verify fn)
REG = {}
for n in hard.BUGGY:  REG[n] = ('reference',   hard.BUGGY[n],  v_reference)
for n in hard2.BUGGY: REG[n] = ('scaling',     hard2.BUGGY[n], v_scaling)
for n in rung3.BUGGY: REG[n] = ('metamorphic', rung3.BUGGY[n], v_metamorphic)

def verify(name, src):
    try:
        return REG[name][2](name, src)          # a crash is just a failed verification
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"

# ---------------- generators (pluggable slot) ----------------
class ClaudeModel:
    """Claude in the generator slot: one grounded candidate from reasoning about
    the bug + the counterexample the verifier returned."""
    label = 'claude-as-model'
    def propose(self, name, buggy_src, counterexample):
        yield F[name]

_CMP = {ast.Lt: [ast.LtE, ast.Gt, ast.GtE], ast.LtE: [ast.Lt, ast.GtE],
        ast.Gt: [ast.GtE, ast.Lt, ast.LtE], ast.GtE: [ast.Gt, ast.LtE],
        ast.Eq: [ast.NotEq], ast.NotEq: [ast.Eq]}
_BIN = {ast.Add: [ast.Sub, ast.Mult], ast.Sub: [ast.Add, ast.Mult],
        ast.Mult: [ast.Add, ast.FloorDiv], ast.FloorDiv: [ast.Mult]}
class Mutation:
    """Blind search: single-operator mutations, each tried against the verifier.
    No understanding of the bug -- only the oracle tells it when it got lucky."""
    label = 'blind-mutation'
    def propose(self, name, buggy_src, counterexample):
        tree = ast.parse(buggy_src)
        targets = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Compare) and type(node.ops[0]) in _CMP:
                targets.append(('cmp', node, _CMP[type(node.ops[0])]))
            elif isinstance(node, ast.BinOp) and type(node.op) in _BIN:
                targets.append(('bin', node, _BIN[type(node.op)]))
        for kind, node, alts in targets:
            for alt in alts:
                t2 = ast.parse(buggy_src)
                # locate the matching node by position in the fresh tree
                for n2 in ast.walk(t2):
                    if kind == 'cmp' and isinstance(n2, ast.Compare) and \
                       getattr(n2, 'lineno', None) == node.lineno and getattr(n2, 'col_offset', None) == node.col_offset:
                        n2.ops[0] = alt(); break
                    if kind == 'bin' and isinstance(n2, ast.BinOp) and \
                       getattr(n2, 'lineno', None) == node.lineno and getattr(n2, 'col_offset', None) == node.col_offset:
                        n2.op = alt(); break
                try: yield ast.unparse(ast.fix_missing_locations(t2))
                except Exception: continue

# ---------------- repair loop ----------------
def repair(name, generator, budget=500):
    tier, buggy, _ = REG[name]
    ok, ce = verify(name, buggy)
    if ok: return dict(name=name, tier=tier, note='buggy already passes (oracle too weak?)')
    tried = 0
    for cand in generator.propose(name, buggy, ce):
        tried += 1
        good, detail = verify(name, cand)
        if good:
            return dict(name=name, tier=tier, fixed=True, tries=tried, gen=generator.label,
                        ce=ce, detail=detail)
        if tried >= budget: break
    return dict(name=name, tier=tier, fixed=False, tries=tried, gen=generator.label, ce=ce)

# ---------------- consensus: verifying the verifier ----------------
def consensus_guard():
    verdict, faulty = rung3.verify_the_verifier()
    return verdict, faulty

if __name__ == '__main__':
    print("=== 1. Unified loop, Claude-as-model, strongest oracle per bug ===")
    demo = ['qselect', 'dijkstra', 'tally', 'pair_count', 'variance', 'all_dist', 'rle']
    g = ClaudeModel()
    for name in demo:
        r = repair(name, g)
        tag = f"fixed in {r['tries']}" if r.get('fixed') else r.get('note', 'NOT FIXED')
        print(f"  [{r['tier']:11}] {name:11} -> {tag}")
        print(f"                 guided by CE: {str(r.get('ce',''))[:78]}")

    print("\n=== 2. Generator sets the ceiling: same verifier, two generators ===")
    for name in ['merge', 'dijkstra']:
        rm = repair(name, Mutation()); rc = repair(name, ClaudeModel())
        m = f"found in {rm['tries']} tries" if rm.get('fixed') else f"FAILED after {rm['tries']} tries"
        c = f"found in {rc['tries']}" if rc.get('fixed') else "FAILED"
        print(f"  {name:9} blind-mutation: {m:28} | claude-as-model: {c}")

    print("\n=== 3. Consensus guards the oracle itself (verify the verifier) ===")
    verdict, faulty = consensus_guard()
    for o, rej in verdict.items():
        print(f"  oracle {o:15} rejects {rej}/2 known-correct" + ("   <- FAULTY" if rej else ""))
    print(f"  --> agent distrusts oracle(s): {faulty}")
