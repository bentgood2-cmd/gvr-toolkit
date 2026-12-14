"""P-E7 baseline: frozen v0.4.9 on the C2e HELD items only (same H/N narrations, same attribution rule as runner_e)."""
import sys, json, copy, os
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, ".")
from lean_humanizer import HumanizedSegment as HS, Lean4ProofParser, Lean4SubprocessChecker, ProofAlignmentVerifier
import authored_e as AE
ck = Lean4SubprocessChecker(lean_bin=os.environ["LH_LEAN_BIN"], project_dir=os.environ["LH_PROJECT"], timeout_sec=900)
v = ProofAlignmentVerifier(compiler=ck)
out = []
for s in json.load(open("c2e_selection.json"))[sys.argv[2]]:
    key = s["file"].split("/")[-1][:-5]; src = open(s["file"]).read()
    spec = Lean4ProofParser().parse(src); v.prepare(spec)
    hseg = AE.H[key]; herrs = {(f.code, f.step_id) for f in v.verify(spec, [HS(**x) for x in hseg]).findings if f.severity == "ERROR"}
    nseg = copy.deepcopy(hseg); patch = AE.N.get(key, {})
    for x in nseg:
        if x["step_id"] in patch: x["prose"], x["cited_symbols"] = patch[x["step_id"]][0], list(patch[x["step_id"]][1])
    new = {(f.code, f.step_id) for f in v.verify(spec, [HS(**x) for x in nseg]).findings if f.severity == "ERROR"} - herrs
    out.append({"key": key, "kind": AE.KIND.get(key), "H_errors": sorted(herrs), "N_detected": any(sid in patch for _, sid in new), "N_new": sorted(new)})
    print(key, out[-1]["kind"], out[-1]["N_detected"], out[-1]["H_errors"], flush=True)
json.dump(out, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
