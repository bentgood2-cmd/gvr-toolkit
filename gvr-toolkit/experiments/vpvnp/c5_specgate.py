"""C5: does gating the SPEC (relation ablation / reference mutation) detect or localize
spec defects that the toolkit's candidate gate cannot?  (PREREG.md)

Operational definitions (fixed before running):
  candidate gate DETECTS a defect  := gate() ESCALATEs with >= 1 survivor that triage
                                      (vs a 2000-input trusted reference) calls a real gap.
  spec gate LOCALIZES a defect     := relation ablation marks exactly the planted relation
                                      dead (kills no mutant on its own).
  false alarm (correct spec)       := candidate gate real-gap survivor, or any relation marked dead.
"""
import json
from gvr import ReferenceVerifier, gate, triage
from corpus import CORPUS, sites, apply, make_run
from c5_specgate_defs import *

out = {}
for f, fname in FN.items():
    src, ref, _ = CORPUS[fname]; run = make_run()
    trusted = lambda s: ref(*s)
    muts = [(f"m{j}", apply(src, [s])) for j, s in enumerate(sites(src))]
    def distinguish(a, b):
        for inp in rand_inputs(f, 2000, seed=7):
            try:
                if run(b, inp) != trusted(inp): return True
            except Exception:
                return True
        return False
    for spec, mk in SPECS.items():
        rels, samp, planted = mk(f)
        V = relation_verifier(rels, run, samp, f)
        assert V.check(src).ok, (f, spec)
        g = gate(src, V, lambda c: muts)
        t = triage(src, g.survivors, distinguish)
        crash = {lbl for lbl, m in muts if not relation_verifier([], run, samp, f).check(m).ok}
        kills = {r: {lbl for lbl, m in muts if not relation_verifier([r], run, samp, f).check(m).ok} - crash for r in rels}
        dead = [r for r, k in kills.items() if not k]
        unique = {r: len(k - set().union(*[kills[o] for o in rels if o != r])) for r, k in kills.items()}
        out[f"{f}/{spec}"] = {"gate": g.decision, "real_gaps": len(t["gaps"]), "equivalent": len(t["equivalent"]),
                              "cand_gate_detects": len(t["gaps"]) > 0, "dead_relations": dead,
                              "unique_kills": unique, "planted_dead": planted,
                              "spec_gate_localizes": planted is not None and dead == [planted]}
        print(f"{f:5s} {spec:15s} gate={g.decision:10s} real_gaps={len(t['gaps']):2d} dead={dead} unique={unique}")

# (iv) wrong-but-strong reference: intent = ascending sort; spec and candidate both say descending.
run = make_run()
wrong_src = CORPUS["insertion_sort"][0].replace("a[j - 1] > a[j]", "a[j - 1] < a[j]")
Vw = ReferenceVerifier(lambda i: sorted(i[0], reverse=True), run, lambda n: rand_inputs("sort", n), n=200)
assert Vw.check(wrong_src).ok
gw = gate(wrong_src, Vw, lambda c: [(f"m{j}", apply(c, [s])) for j, s in enumerate(sites(c))])
# reference mutation: perturb the wrong reference; does the verdict on the candidate flip? (sensitivity)
ref_mutants = [lambda i: sorted(i[0]), lambda i: sorted(i[0], reverse=True)[:-1] if i[0] else [], lambda i: list(i[0])]
flips = sum(not ReferenceVerifier(rm, run, lambda n: rand_inputs("sort", n), n=200).check(wrong_src).ok for rm in ref_mutants)
def dist_wrong(a, b):
    for inp in rand_inputs("sort", 2000, seed=7):
        try:
            if run(b, inp) != sorted(inp[0], reverse=True): return True
        except Exception: return True
    return False
tw = triage(wrong_src, gw.survivors, dist_wrong)
intent_fail = not ReferenceVerifier(lambda i: sorted(i[0]), run, lambda n: rand_inputs("sort", n), n=200).check(wrong_src).ok
out["sort/wrong_but_strong"] = {"candidate_violates_intent": intent_fail, "survivor_triage": {k: len(v) for k, v in tw.items()}, "gate": gw.decision, "killed": gw.killed, "total": gw.total,
                                "spec_mutants_flipping_verdict": f"{flips}/{len(ref_mutants)}",
                                "cand_gate_detects": len(tw["gaps"]) > 0,
                                "spec_gate_detects": False}
print("sort  wrong_but_strong", out["sort/wrong_but_strong"])

ctrl = [v for k, v in out.items() if k.endswith("/correct")]
summary = {
  "false_alarms_on_correct": {"cand_gate": sum(v["cand_gate_detects"] for v in ctrl), "spec_gate_dead": sum(bool(v["dead_relations"]) for v in ctrl)},
  "vacuous": {"cand_gate_detects": sum(out[f"{f}/vacuous"]["cand_gate_detects"] for f in FN), "spec_gate_localizes": sum(out[f"{f}/vacuous"]["spec_gate_localizes"] for f in FN), "n": 3},
  "weak_sampler": {"cand_gate_detects": sum(out[f"{f}/weak_sampler"]["cand_gate_detects"] for f in FN), "spec_gate_flags": sum(bool(out[f"{f}/weak_sampler"]["dead_relations"]) for f in FN), "n": 3},
  "weaker_property": {"cand_gate_detects": sum(out[f"{f}/weaker_property"]["cand_gate_detects"] for f in FN), "spec_gate_flags": sum(bool(out[f"{f}/weaker_property"]["dead_relations"]) for f in FN), "n": 3},
}
print(json.dumps(summary, indent=1))
json.dump({"cases": out, "summary": summary}, open("results/c5.json", "w"), indent=1)
