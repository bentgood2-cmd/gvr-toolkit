"""Re-derive the experiment outcomes through the SHIPPED modules, so the code that goes
into gvr/ is the code the numbers describe. Any mismatch fails loudly."""
import json, math, random
import numpy as np
from gvr import ReferenceVerifier, Verdict, Verifier, MetamorphicVerifier
from gvr.strength import estimate_strength, sample_combinations
from gvr.invariance import probe_invariance
from gvr.impossibility import certify_affine, IMPOSSIBLE
from gvr.spec_gate import ablate_relations
from corpus import CORPUS, sites, apply, homs, make_run
import c4_impossible as C4

report = {}

# ---- strength: CP coverage of estimate_strength on the exact k=2 population (is_prime, insertion_sort, leap_year)
cov = []
for name in ("is_prime", "insertion_sort", "leap_year"):
    src, ref, samp = CORPUS[name]; run = make_run()
    v = ReferenceVerifier(lambda i, ref=ref: ref(*i), run, samp, n=200)
    S = sites(src)
    pop = [(str(c), apply(src, [S[j] for j in c])) for c in homs(S, 2)]
    truth = np.mean([v.check(m).ok for _, m in pop])
    hits = [ (lambda e: e.ci[0] <= 1 - truth <= e.ci[1])(estimate_strength(src, v, pop, n=50, seed=s)) for s in range(200)]
    cov.append(float(np.mean(hits)))
    # sample_combinations draws only node-distinct combos
    d = sample_combinations(S, 2, lambda c: c[0][0] != c[1][0])
    assert all((lambda lc: lc[1][0][0] != lc[1][1][0])(d(random.Random(s))) for s in range(200))
report["strength_cp_coverage_n50"] = cov
assert min(cov) >= 0.93, cov

# ---- invariance: reproduce C3 part 2 (V_abs) and part 3 (physics) through probe_invariance
c3 = json.load(open("results/c3.json"))
blind = 0
for s in range(200):
    r = np.random.default_rng(1000 + s); d, m = 4, 8
    cstar = r.integers(-3, 4, d)
    if not cstar.any(): cstar[0] = 1
    xs = r.choice(np.arange(-5, 6), m, replace=False); Phi = np.vander(xs, d, increasing=True); Fs = Phi @ cstar
    class Vabs(Verifier):
        def check(self, c): return Verdict(bool((np.abs(Phi @ np.asarray(c)) == np.abs(Fs)).all()))
    blind += "negate" in probe_invariance(cstar, Vabs(), [("negate", lambda c: -c)]).blind_to
assert blind == c3["part2"]["V_abs"]["probe_found_survivor"] == 200
from gvr.domains import physics as P
from c3_signed import Conservation, struct_phys
rep = probe_invariance(P.S0_TRUE, Conservation(), [(n, (lambda s, v=v: v)) for n, v in struct_phys(P.S0_TRUE)])
assert not rep.errored, rep.errored
assert rep.blind_to == c3["part3"]["probe_survivors"], rep
report["invariance"] = {"V_abs_blind": blind, "physics_blind_to": rep.blind_to, "physics_sees": rep.sees}

# ---- impossibility: all 600 C4 instances, decisions must match the experiment and brute force
c4 = json.load(open("results/c4.json"))["rows"]
i, mism, false_cert = 0, 0, 0
for k, box, n_inst in ((3, 3, 480), (5, 3, 120)):
    for s in range(n_inst):
        rng = np.random.default_rng(s)
        kind = ["possible", "out_of_span", "outside_box", "fractional", "rank_deficient", "rank_deficient_outside_box"][s % 6]
        xs, Bx, f0, t = C4.instance(rng, k, k + 3, box, kind)
        cert = certify_affine(Bx.tolist(), f0.tolist(), t.tolist(), box=box)
        row = c4[i]; i += 1
        mism += (cert.status == IMPOSSIBLE) != (row["cert"] not in (None, "None"))
        false_cert += cert.status == IMPOSSIBLE and row["truth_possible"]
assert mism == 0 and false_cert == 0, (mism, false_cert)
report["impossibility"] = {"instances": i, "mismatches_vs_experiment": mism, "false_certificates": false_cert}

# ---- spec gate: reproduce C5 'dead' lists through ablate_relations
import c5_specgate_defs as D
c5 = json.load(open("results/c5.json"))["cases"]
checked = 0
for f, fname in D.FN.items():
    src = CORPUS[fname][0]; run = make_run()
    muts = [(f"m{j}", apply(src, [s])) for j, s in enumerate(sites(src))]
    for spec, mk in D.SPECS.items():
        rels, samp, planted = mk(f)
        V = D.relation_verifier(rels, run, samp, f)
        executes = V.relations[0][1]
        rep = ablate_relations(V.relations[1:], muts, executes=executes)
        assert rep.unexercised == c5[f"{f}/{spec}"]["dead_relations"], (f, spec, rep.unexercised)
        checked += 1
report["spec_gate"] = {"cases_reproduced": checked}

print(json.dumps(report, indent=1))
json.dump(report, open("results/validate_modules.json", "w"), indent=1)
print("ALL MODULE RE-DERIVATIONS MATCH")
