"""Tier H runner (v0.5.3 confirmation). Usage: python3 -I runner_h.py <toolkit_src> <out.json>
Same as Tier G, except M9 skips steps where the "stale" goal is still one of the goals after the step
(on Tiers E–G all M9 misses were such cases: the mutant then names a real remaining goal, which is not an error).
Per theorem: C1 with both kernels + snapshot; M1–M11 (Tier E operators, imported unchanged); offline replay of C1;
for the 12 selected theorems, Claude's honest (H) and erroneous (N) narrations from authored_g.py."""
import copy, json, os, re, sys, time
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, "/home/claude/tierE"); sys.path.insert(0, os.getcwd())
import runner_e as RE  # noqa: E402
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as HS, Lean4ProofParser,  # noqa: E402
                            Lean4SubprocessChecker, ProofAlignmentVerifier, RecordingCompiler, SecondKernelChecker,
                            SnapshotCompiler)
try:
    import authored_h as AG
except ImportError:
    AG = None
LEAN = os.environ.get("LH_LEAN_BIN", "lean")
PROJECT = os.environ.get("LH_PROJECT") or None
OPS = ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M10", "M11")


class Fixed:
    def __init__(self, segs): self.segs = segs
    def generate_initial(self, spec): return [HS(**x) for x in self.segs]
    def repair(self, spec, segs, rep): return segs


def m9(segs, spec):
    s = copy.deepcopy(segs)
    norm = lambda t: re.sub(r"\s+", "", t or "")
    for x, st in zip(s, spec.steps):
        gb, ga = st.goals_before, st.goals_after
        if not gb or not ga: continue
        tb, ta = RE._target(gb[0]), RE._target(ga[0])
        if not tb or not ta or tb == ta or "⋯" in tb or "⋯" in ta or "\n" in tb: continue
        if any(norm(RE._target(g)) == norm(tb) for g in ga): continue  # still a goal after the step: not stale
        for m in re.finditer(r"`([^`]+)`", x["prose"]):
            if norm(m.group(1)) == norm(ta) and RE.AFTER_MARK.search(x["prose"][:m.start()]):
                x["prose"] = x["prose"][:m.start()] + f"`{tb}`" + x["prose"][m.end():]
                return s, x["step_id"]
    return None


def errs(rep):
    return {(f.code, f.step_id) for f in rep.findings if f.severity == "ERROR"}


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
                   second_kernel=res.second_kernel, unaligned=sum(f.code == "STEP_UNALIGNED" for f in res.report.findings))
        snap = res.oracle_snapshot
        segs = [{"step_id": x.step_id, "tactic": x.tactic, "prose": x.prose, "cited_symbols": x.cited_symbols} for x in res.segments]
        t = time.perf_counter()
        sc = SnapshotCompiler(json.loads(json.dumps(snap)))
        rr = GenerateVerifyRepairEngine(backend=Fixed(segs), verifier=ProofAlignmentVerifier(compiler=sc), max_repairs=0).run(src)
        row["S0"] = {"time": time.perf_counter() - t, "misses": len(sc.misses),
                     "same": (rr.converged, rr.kernel_verified, sorted(c for c, _ in errs(rr.report))) ==
                             (res.converged, res.kernel_verified, sorted(c for c, _ in errs(res.report)))}
        spec_l = Lean4ProofParser().parse(src); v.prepare(spec_l)
        clean = errs(v.verify(spec_l, [HS(**x) for x in segs]))
        row["c1_clean_errors"] = sorted({c for c, _ in clean})
        muts = []
        for op in OPS:
            m = RE.mutate(op, segs, spec_l) if op in OPS[:8] else (m9(segs, spec_l) if op == "M9" else RE.mutate_sem(op, segs, spec_l))
            if not m:
                continue
            msegs, loc = m
            hit, whit, new = RE.detect(op, v.verify(spec_l, [HS(**x) for x in msegs]), clean, loc)
            muts.append({"op": op, "loc": loc, "hit": hit, "warn_hit": whit, "new": new})
        row["mutations"] = muts
        key = sv["file"].split("/")[-1][:-5]
        if AG is not None and key in AG.H:
            hseg = AG.H[key]
            hrep = v.verify(spec_l, [HS(**x) for x in hseg])
            herrs = errs(hrep)
            nseg = copy.deepcopy(hseg); patch = AG.N[key]
            for x in nseg:
                if x["step_id"] in patch:
                    prose, cited = patch[x["step_id"]]
                    x["prose"], x["cited_symbols"] = prose, list(cited)
            new = errs(v.verify(spec_l, [HS(**x) for x in nseg])) - herrs
            row["c2"] = {"H_errors": sorted(c for c, _ in herrs),
                         "H_findings": [(f.severity, f.code, f.step_id, f.message[:160]) for f in hrep.findings],
                         "N_detected": any(sid in patch for _, sid in new), "N_new": sorted(new), "N_kind": AG.KIND[key]}
        rows.append(row)
        json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    print(len(rows), "rows ->", sys.argv[2])


if __name__ == "__main__":
    main()
