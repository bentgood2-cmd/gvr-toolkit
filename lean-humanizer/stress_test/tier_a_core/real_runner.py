"""Tier A runner. Usage: python3 -I real_runner.py <toolkit_src> <DEV|HELD> <out.json>"""
import copy, json, re, sys, time, subprocess
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, ".")
import lean_humanizer.repl as R
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as HS, Lean4ProofParser,
                            Lean4SubprocessChecker, LocalLLMHumanizerBackend, ProofAlignmentVerifier)
import authored_c2 as A
LEAN = "/tmp/lean-4.36.0-linux/bin/lean"
launch = {"n": 0}; _real = subprocess.run
def _count(cmd, *a, **k):
    if "--version" not in cmd and not any(str(x).endswith(".c") for x in cmd): launch["n"] += 1
    return _real(cmd, *a, **k)
R.subprocess.run = _count
REL_SPAN = re.compile(r"`([^`]*(?:≤|≥|≠|↔|=|<|>)[^`]*)`")
AUTOMATION = {"simp", "simp_all", "omega", "grind", "decide", "simpa", "simp_arith", "norm_num"}

def mutate(op, segs, spec):
    """Return (mutated_segments, location_step_id) or None if not applicable."""
    s = copy.deepcopy(segs); ids = [x["step_id"] for x in s]
    if op == "M1":
        for x in s:
            for m in REL_SPAN.finditer(x["prose"]):
                span = m.group(1)
                if any(t in span for t in ("<*>", "<$>", ":=", "=>", "<;>", ">>=")): continue
                num = re.search(r"(?<![\w.#])\d+(?![\w#])", span)
                if num: new = span[:num.start()] + str(int(num.group()) + 1) + span[num.end():]
                elif " = " in span: new = span.replace(" = ", " ≠ ", 1)
                elif "≤" in span: new = span.replace("≤", ">", 1)
                elif " < " in span: new = span.replace(" < ", " ≥ ", 1)
                else: continue
                x["prose"] = x["prose"].replace(f"`{span}`", f"`{new}`", 1); return s, x["step_id"]
        return None
    if op == "M2":
        for x, st in zip(s, spec.steps):
            for sym in st.referenced_symbols:
                if ("." in sym or "_" in sym) and f"`{sym}`" in x["prose"]:
                    x["prose"] = x["prose"].replace(f"`{sym}`", f"`{sym}_aux`", 1)
                    x["cited_symbols"] = [c if c != sym else sym + "_aux" for c in x["cited_symbols"]]
                    return s, x["step_id"]
            for sym in st.referenced_symbols:
                if ("." in sym or "_" in sym) and re.search(r"(?<![\w.`])" + re.escape(sym) + r"(?![\w`])", x["prose"]):
                    x["prose"] = re.sub(r"(?<![\w.`])" + re.escape(sym) + r"(?![\w`])", sym + "_aux", x["prose"], count=1)
                    x["cited_symbols"] = [c if c != sym else sym + "_aux" for c in x["cited_symbols"]]
                    return s, x["step_id"]
        return None
    if op == "M3":
        p = s[0]["prose"]; s[0]["prose"] = "By the Cauchy–Schwarz inequality, " + p[:1].lower() + p[1:]
        return s, s[0]["step_id"]
    if op == "M4":
        for x, st in zip(s, spec.steps):
            if st.introduced_symbols:
                for b in st.introduced_symbols:
                    x["prose"] = re.sub(r"(?<![\w'.])" + re.escape(b) + r"(?![\w'!?])", "it", x["prose"])
                x["cited_symbols"] = [c for c in x["cited_symbols"] if c not in st.introduced_symbols]
                return s, x["step_id"]
        return None
    if op == "M5":
        return (s[:-1], ids[-1]) if len(s) >= 2 else None
    if op == "M6":
        if len(s) < 2: return None
        s[0], s[1] = s[1], s[0]; return s, None
    if op == "M7":
        return [s[0], copy.deepcopy(s[0])] + s[1:], s[0]["step_id"]
    if op == "M8":
        ctx = " ".join(st.raw for st in spec.steps)
        if re.search(r"\binduction", ctx): return None
        for x, st in zip(s, spec.steps):
            if st.tactic in AUTOMATION:
                p = x["prose"]; x["prose"] = "By induction on the structure, " + p[:1].lower() + p[1:]
                return s, x["step_id"]
        return None

STRUCT = {"M5": {"MISSING_STEP", "UNCLOSED_GOAL"}, "M6": {"ORDER_VIOLATION", "UNCLOSED_GOAL"}, "M7": {"DUPLICATE_SEGMENT"}}

def detect(op, rep, clean_errs, loc):
    errs = {(f.code, f.step_id) for f in rep.findings if f.severity == "ERROR"}
    warns = {(f.code, f.step_id) for f in rep.findings if f.severity == "WARN"}
    new = errs - clean_errs
    if op in STRUCT:
        hit = any(c in STRUCT[op] for c, _ in new)
    else:
        hit = any(sid == loc for _, sid in new)
    whit = any(sid == loc for _, sid in warns) if op == "M1" else False
    return hit, whit, sorted(c for c, _ in new)

def main():
    surv = [s for s in json.load(open("survivors.json")) if s["split"] == sys.argv[2]]
    sel = {x["file"] for x in json.load(open("c2_selection.json"))[sys.argv[2]]}
    ck = Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300)
    v = ProofAlignmentVerifier(compiler=ck); vs = ProofAlignmentVerifier(compiler=ck, claims="strict")
    rows = []
    for k, sv in enumerate(surv):
        src = open(sv["file"]).read(); row = {"file": sv["file"], "family": sv["family"], "length": sv["length"],
                                               "source": sv["source"], "path": sv["path"], "name": sv["name"]}
        try:
            spec = Lean4ProofParser().parse(src)
        except Exception as e:
            row["parse_error"] = f"{type(e).__name__}: {e}"[:300]; rows.append(row); continue
        row["n_steps"] = len(spec.steps)
        launch["n"] = 0; t = time.perf_counter()
        try:
            res = GenerateVerifyRepairEngine(verifier=v).run(src)
        except Exception as e:
            row["engine_crash"] = f"{type(e).__name__}: {e}"[:300]; rows.append(row); continue
        row.update(c1_time=time.perf_counter() - t, c1_launches=launch["n"], c1_converged=res.converged,
                   kernel_verified=res.kernel_verified, c1_it0=res.trace[0].finding_codes,
                   c1_it0_errors=[f.code for f in v.verify(Lean4ProofParser().parse(src), res.segments).findings if f.severity == "ERROR"] if False else None,
                   unaligned=sum(1 for f in res.report.findings if f.code == "STEP_UNALIGNED"),
                   claims=res.report.claims)
        spec = Lean4ProofParser().parse(src); v.prepare(spec); vs.prepare(spec)
        base_segs = [{"step_id": x.step_id, "tactic": x.tactic, "prose": x.prose, "cited_symbols": x.cited_symbols} for x in res.segments]
        clean = v.verify(spec, [HS(**x) for x in base_segs])
        row["c1_clean_errors"] = sorted({f.code for f in clean.findings if f.severity == "ERROR"})
        bases = [("C1", base_segs, clean)]
        if sv["file"] in sel:
            key = sv["file"].split("/")[-1][:-5]; hseg = A.H[key]
            be = LocalLLMHumanizerBackend(transport=lambda u, p, t, h=hseg: {"message": {"content": json.dumps({"segments": h})}})
            r2 = GenerateVerifyRepairEngine(backend=be, verifier=v).run(src)
            row["c2"] = {"it0": r2.trace[0].finding_codes, "converged": r2.converged,
                         "it0_errors": sorted({f for f in r2.trace[0].finding_codes} - {"UNVERIFIED_CLAIM", "UNRESOLVED_SYMBOL", "STEP_UNALIGNED"}),
                         "used_fallback": be.used_fallback, "iterations": r2.iterations}
            c2clean = v.verify(spec, [HS(**x) for x in hseg])
            row["c2"]["findings"] = [(f.severity, f.code, f.step_id, f.message[:160]) for f in c2clean.findings]
            bases.append(("C2", hseg, c2clean))
        muts = []
        for bname, segs, cleanrep in bases:
            clean_errs = {(f.code, f.step_id) for f in cleanrep.findings if f.severity == "ERROR"}
            for op in ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8"):
                m = mutate(op, segs, spec)
                if not m: continue
                msegs, loc = m
                rep = v.verify(spec, [HS(**x) for x in msegs])
                hit, whit, new = detect(op, rep, clean_errs, loc)
                rec = {"base": bname, "op": op, "loc": loc, "hit": hit, "warn_hit": whit, "new": new}
                if op == "M1":
                    clean_s = {(f.code, f.step_id) for f in vs.verify(spec, [HS(**x) for x in segs]).findings if f.severity == "ERROR"}
                    reps = vs.verify(spec, [HS(**x) for x in msegs])
                    rec["strict_hit"] = detect(op, reps, clean_s, loc)[0]
                muts.append(rec)
        row["mutations"] = muts
        rows.append(row)
        if k % 25 == 0: print(f"{k}/{len(surv)}", flush=True)
    json.dump(rows, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
    print(len(rows), "rows ->", sys.argv[3])

if __name__ == "__main__":
    main()
