"""Tier F runner: the oracle (v0.5.1). Usage: python3 -I runner_f.py <toolkit_src> <out.json>
Env: LH_LEAN_BIN, LH_PROJECT (mathlib4). Mutation operators M1–M11 are Tier E's, imported unchanged from runner_e.py."""
import copy, json, os, subprocess, sys, tempfile, time
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, "/home/claude/tierE")
import runner_e as RE  # noqa: E402  (operators + attribution rule, unchanged)
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as HS, Lean4ProofParser,  # noqa: E402
                            Lean4SubprocessChecker, ProofAlignmentVerifier, RecordingCompiler, SecondKernelChecker,
                            SnapshotCompiler)
from lean_humanizer.oracle import export_theorem_names  # noqa: E402

LEAN = os.environ.get("LH_LEAN_BIN", "lean")
PROJECT = os.environ.get("LH_PROJECT") or None
CHEAT = "\n\naxiom lh_cheat : False\n\ntheorem lh_cheat_thm : 1 = 2 := by\n  exact lh_cheat.elim\n"
OPS = ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M10", "M11")


class Fixed:
    def __init__(self, segs): self.segs = segs
    def generate_initial(self, spec): return [HS(**x) for x in self.segs]
    def repair(self, spec, segs, rep): return segs


def errs(rep):
    return {(f.code, f.step_id) for f in rep.findings if f.severity == "ERROR"}


def tamper(sk, src, names):
    """K1: export the closure, give the target theorem another theorem's proof term (different statement, same
    universe parameters), and ask nanoda. Returns 'rejected' | 'accepted' | 'n/a' (no suitable donor)."""
    with tempfile.TemporaryDirectory(prefix="lh_k1_") as tmp:
        open(os.path.join(tmp, "LhOracle.lean"), "w").write(src)
        env = sk._env(); lp = sk._base_lean_path(); env["LEAN_PATH"] = lp
        subprocess.run([sk.lean_bin, f"--root={tmp}", "-o", os.path.join(tmp, "LhOracle.olean"), os.path.join(tmp, "LhOracle.lean")],
                       capture_output=True, env=env, cwd=tmp, timeout=900, check=True)
        env["LEAN_PATH"] = tmp + os.pathsep + lp
        ex = subprocess.run([sk.leanexport_bin, "LhOracle", "--", *names], capture_output=True, text=True, env=env, cwd=tmp,
                            timeout=900).stdout
        lines = ex.splitlines()
        thm_lines = [(i, json.loads(l)) for i, l in enumerate(lines) if l.startswith('{"thm"')]
        tnames = export_theorem_names(ex)
        target = names[0]
        if target not in tnames:
            return "n/a", ""
        i_t, t = thm_lines[tnames.index(target)]
        donors = [(j, d) for (j, d), n in zip(thm_lines, tnames)
                  if n != target and d["thm"]["type"] != t["thm"]["type"] and d["thm"]["levelParams"] == t["thm"]["levelParams"]]
        if not donors:
            return "n/a", ""
        j, d = donors[-1]
        t2 = copy.deepcopy(t); t2["thm"]["value"] = d["thm"]["value"]
        lines[i_t] = json.dumps(t2, separators=(",", ":"))
        path = os.path.join(tmp, "k1.ndjson"); open(path, "w").write("\n".join(lines) + "\n")
        cfg = os.path.join(tmp, "k1.json")
        json.dump({"export_file_path": path, "use_stdin": False, "permitted_axioms": sk.allowed_axioms,
                   "unpermitted_axiom_hard_error": False, "nat_extension": True, "string_extension": True,
                   "print_success_message": True}, open(cfg, "w"))
        r = subprocess.run([sk.nanoda_bin, cfg], capture_output=True, text=True, timeout=900)
        return ("rejected" if r.returncode != 0 else "accepted"), tnames[[x for x, _ in thm_lines].index(j)]


def main():
    surv = [s for s in json.load(open("survivors.json")) if s["split"] == "HELD"]
    sk = SecondKernelChecker(lean_bin=LEAN, project_dir=PROJECT, timeout_sec=900)
    rows = []
    for n, sv in enumerate(surv):
        if n % 10 == 0:
            print(f"{n}/{len(surv)}", flush=True)
        src = open(sv["file"]).read()
        row = {k: sv[k] for k in ("file", "name", "family", "length", "source", "path")}
        try:
            spec = Lean4ProofParser().parse(src)
        except Exception as e:
            row["parse_error"] = f"{type(e).__name__}: {e}"[:300]; rows.append(row); continue
        rec = RecordingCompiler(Lean4SubprocessChecker(lean_bin=LEAN, project_dir=PROJECT, timeout_sec=900),
                                meta={"lean": "4.36.0", "project_rev": "fc4f59e"})
        v = ProofAlignmentVerifier(compiler=rec)
        t = time.perf_counter()
        try:
            res = GenerateVerifyRepairEngine(verifier=v, second_kernel=sk).run(src)
        except Exception as e:
            row["engine_crash"] = f"{type(e).__name__}: {e}"[:300]; rows.append(row); continue
        row.update(c1_time=time.perf_counter() - t, c1_converged=res.converged, kernel_verified=res.kernel_verified,
                   lean_kernel=bool(res.report.compiler_check and res.report.compiler_check.passed),
                   c1_it0=res.trace[0].finding_codes, second_kernel=res.second_kernel,
                   snapshot_sha=res.oracle_snapshot_sha256, snapshot_bytes=len(json.dumps(res.oracle_snapshot)))
        snap = res.oracle_snapshot
        names = (res.second_kernel or {}).get("targets") or []
        # K1 tamper
        if names:
            try:
                k1, donor = tamper(sk, src, names)
            except Exception as e:
                k1, donor = "error", f"{type(e).__name__}: {e}"[:200]
            row["K1"], row["K1_donor"] = k1, donor
        # K2 custom axiom
        try:
            v2 = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, project_dir=PROJECT, timeout_sec=900))
            r2 = GenerateVerifyRepairEngine(verifier=v2, second_kernel=sk).run(src + CHEAT, theorem=spec.name)
            row["K2"] = {"converged": r2.converged, "kernel_verified": r2.kernel_verified,
                         "codes": sorted({f.code for f in r2.report.findings if f.severity == "ERROR"}),
                         "second_kernel_direct": sk.check(src + CHEAT).verdict}
        except Exception as e:
            row["K2"] = {"error": f"{type(e).__name__}: {e}"[:200]}
        # S0 replay of the same narration
        segs = [{"step_id": x.step_id, "tactic": x.tactic, "prose": x.prose, "cited_symbols": x.cited_symbols} for x in res.segments]
        t = time.perf_counter()
        sc = SnapshotCompiler(json.loads(json.dumps(snap)))
        rr = GenerateVerifyRepairEngine(backend=Fixed(segs), verifier=ProofAlignmentVerifier(compiler=sc), max_repairs=0).run(src)
        row["S0"] = {"time": time.perf_counter() - t, "misses": len(sc.misses), "converged": rr.converged,
                     "kernel_verified": rr.kernel_verified, "errors": sorted(c for c, _ in errs(rr.report)),
                     "live_errors": sorted(c for c, _ in errs(res.report)),
                     "same": (rr.converged, rr.kernel_verified, sorted(c for c, _ in errs(rr.report))) ==
                             (res.converged, res.kernel_verified, sorted(c for c, _ in errs(res.report)))}
        # S1 mutations: live vs offline replay of the C1 snapshot
        spec_l = Lean4ProofParser().parse(src); v.prepare(spec_l)
        clean_l = errs(v.verify(spec_l, [HS(**x) for x in segs]))
        row["c1_clean_errors"] = sorted({c for c, _ in clean_l})
        sc_c = SnapshotCompiler(json.loads(json.dumps(snap))); vo = ProofAlignmentVerifier(compiler=sc_c)
        spec_o = Lean4ProofParser().parse(src); vo.prepare(spec_o)
        clean_o = errs(vo.verify(spec_o, [HS(**x) for x in segs]))
        muts = []
        for op in OPS:
            m = RE.mutate(op, segs, spec_l) if op in OPS[:8] else RE.mutate_sem(op, segs, spec_l)
            if not m:
                continue
            msegs, loc = m
            lrep = v.verify(spec_l, [HS(**x) for x in msegs])
            sco = SnapshotCompiler(json.loads(json.dumps(snap))); vo2 = ProofAlignmentVerifier(compiler=sco)
            spec_o2 = Lean4ProofParser().parse(src); vo2.prepare(spec_o2)
            orep = vo2.verify(spec_o2, [HS(**x) for x in msegs])
            lhit, _, lnew = RE.detect(op, lrep, clean_l, loc)
            ohit, _, onew = RE.detect(op, orep, clean_o, loc)
            ohit = ohit or ("ORACLE_INCOMPLETE" in {c for c, _ in errs(orep)})
            muts.append({"op": op, "loc": loc, "live_hit": lhit, "offline_hit": ohit,
                         "live_pass": lrep.passed, "offline_pass": orep.passed,
                         "unsound_pass": orep.passed and not lrep.passed, "misses": len(sco.misses)})
        row["mutations"] = muts
        rows.append(row)
        json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    print(len(rows), "rows ->", sys.argv[2])


if __name__ == "__main__":
    main()
