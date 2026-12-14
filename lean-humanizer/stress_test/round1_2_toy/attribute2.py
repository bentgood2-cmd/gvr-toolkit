"""Exploratory (post-hoc): attribute iteration-0 findings to the patched step for N-classes; re-verify H with v1."""
import json, sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, '.')
from lean_humanizer import Lean4ProofParser, ProofAlignmentVerifier, HumanizedSegment as HS
import authored_outputs2 as A, faults
v = ProofAlignmentVerifier()
for tid in sys.argv[2].split(","):
    spec = Lean4ProofParser().parse(open(f"corpus2/{tid}.lean").read())
    hf = v.verify(spec, [HS(**s) for s in A.H[tid]]).findings
    print(f"{tid} H findings: {[(f.code, f.step_id, f.message[:90]) for f in hf]}")
    for cls in ("N1", "N2", "N3", "N4"):
        pm = getattr(A, cls).get(tid)
        if not pm: continue
        segs = faults.patch(A.H[tid], pm)
        fs = v.verify(spec, [HS(**s) for s in segs]).findings
        hit = [f.code for f in fs if f.step_id in pm and (f.code, f.step_id) not in {(g.code, g.step_id) for g in hf}]
        print(f"   {cls} attributable={bool(hit)} {hit}")
