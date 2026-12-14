"""Tier E runner (Mathlib): Tier B/C/D runner + semantic operators M9-M11 + Claude-authored C2 (H and N).
Tier B runner (Mathlib). Usage: python3 -I runner_b.py <toolkit_src> <DEV|HELD> <out.json>
Env: LH_LEAN_BIN (default lean), LH_PROJECT (Lake project dir, e.g. mathlib4), LH_LLM_ENDPOINT/LH_LLM_MODEL/LH_LLM_STYLE/LH_LLM_N (real-LLM condition), LH_PREREG."""
import copy, json, re, sys, time, subprocess
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, ".")
import lean_humanizer.repl as R
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as HS, Lean4ProofParser,
                            Lean4SubprocessChecker, LocalLLMHumanizerBackend, ProofAlignmentVerifier)
import csv, hashlib, os, random
LEAN = os.environ.get("LH_LEAN_BIN", "lean")
PROJECT = os.environ.get("LH_PROJECT") or None
LLM = os.environ.get("LH_LLM_ENDPOINT")
try:
    import authored_e as AE
except ImportError:
    AE = None
AFTER_MARK = re.compile(r"(?:becomes|into|leaving|leaves|now|to get|reduces to|giving)\W{0,3}$", re.I)

def _target(g):
    return g.split("⊢", 1)[1].strip() if "⊢" in g else None

def _hyps(g):
    out = []
    for ln in g.split("\n"):
        if " : " in ln and not ln.startswith(("⊢", "case ", " ")):
            names, typ = ln.split(" : ", 1)
            for n in names.split():
                out.append((n, typ.strip()))
    return out

def mutate_sem(op, segs, spec):
    s = copy.deepcopy(segs)
    for x, st in zip(s, spec.steps):
        gb, ga = st.goals_before, st.goals_after
        if op == "M9":
            if not gb or not ga: continue
            tb, ta = _target(gb[0]), _target(ga[0])
            if not tb or not ta or tb == ta or "⋯" in tb or "⋯" in ta or "\n" in tb: continue
            for m in re.finditer(r"`([^`]+)`", x["prose"]):
                if re.sub(r"\s+", "", m.group(1)) == re.sub(r"\s+", "", ta) and AFTER_MARK.search(x["prose"][:m.start()]):
                    x["prose"] = x["prose"][:m.start()] + f"`{tb}`" + x["prose"][m.end():]
                    return s, x["step_id"]
        elif op == "M10":
            if ga is None or not gb or len(ga) < len(gb): continue
            p = re.sub(r"\s*The goal becomes `[^`]*`\.", "", x["prose"])
            x["prose"] = p.rstrip() + " This closes the current goal."
            return s, x["step_id"]
        elif op == "M11":
            if not ga or not st.introduced_symbols: continue
            hy = _hyps(ga[0]); types = dict(hy)
            for h in st.introduced_symbols:
                if h not in types or "⋯" in types[h]: continue
                other = [t for n, t in hy if n != h and t != types[h] and "⋯" not in t and "\n" not in t]
                if other:
                    x["prose"] = x["prose"].rstrip() + f" Here {h} : `{other[-1]}`."
                    return s, x["step_id"]
    return None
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
    seed = int(hashlib.sha256(open(os.environ.get("LH_PREREG", "PREREG_B.md"), "rb").read()).hexdigest()[:8], 16)
    pool = sorted(s["file"] for s in surv); random.Random(seed + 7).shuffle(pool)
    sel = set(pool[:int(os.environ.get("LH_LLM_N", "60"))]) if LLM else set()
    audit = []
    ck = Lean4SubprocessChecker(lean_bin=LEAN, project_dir=PROJECT, timeout_sec=900)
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
        if sv["file"] in sel:  # real local LLM (e.g. qwen2.5-coder:7b via Ollama) through the GVR loop
            first = {}
            be = LocalLLMHumanizerBackend(endpoint=LLM, model=os.environ.get("LH_LLM_MODEL", "qwen2.5-coder:7b"),
                                          api_style=os.environ.get("LH_LLM_STYLE", "ollama"), timeout_sec=300)
            orig_gen = be.generate_initial
            def gen(spec_, _o=orig_gen):
                segs = _o(spec_); first["segs"] = [dict(step_id=x.step_id, tactic=x.tactic, prose=x.prose, cited_symbols=x.cited_symbols) for x in segs]
                return segs
            be.generate_initial = gen
            t2 = time.perf_counter()
            r2 = GenerateVerifyRepairEngine(backend=be, verifier=v).run(src)
            errs0 = sorted({f for f in r2.trace[0].finding_codes} - {"UNVERIFIED_CLAIM", "UNRESOLVED_SYMBOL", "STEP_UNALIGNED"})
            row["c2"] = {"it0": r2.trace[0].finding_codes, "it0_errors": errs0, "converged": r2.converged,
                         "used_fallback": be.used_fallback, "iterations": r2.iterations, "time": time.perf_counter() - t2,
                         "final_narrative": r2.final_narrative}
            if first.get("segs") and not be.used_fallback:
                bases.append(("C2", first["segs"], v.verify(spec, [HS(**x) for x in first["segs"]])))
                for x, st in zip(first["segs"], spec.steps):
                    audit.append({"theorem": sv["name"], "file": sv["file"], "step_id": x["step_id"], "lean": st.raw,
                                  "goal_before": (st.goals_before or [""])[0], "prose": x["prose"],
                                  "faithful_Y_N": "", "notes": ""})
                row["c2"]["verifier_accepts_first_output"] = not errs0
        if AE is not None and sv["file"].split("/")[-1][:-5] in AE.H:
            key = sv["file"].split("/")[-1][:-5]; hseg = AE.H[key]
            be2 = LocalLLMHumanizerBackend(transport=lambda u, p, t, h=hseg: {"message": {"content": json.dumps({"segments": h})}})
            r3 = GenerateVerifyRepairEngine(backend=be2, verifier=v).run(src)
            hrep = v.verify(spec, [HS(**x) for x in hseg])
            herrs = {(f.code, f.step_id) for f in hrep.findings if f.severity == "ERROR"}
            nseg = copy.deepcopy(hseg); patch = AE.N.get(key, {})
            for x in nseg:
                if x["step_id"] in patch: x["prose"], x["cited_symbols"] = patch[x["step_id"]][0], list(patch[x["step_id"]][1])
            nrep = v.verify(spec, [HS(**x) for x in nseg])
            new = {(f.code, f.step_id) for f in nrep.findings if f.severity == "ERROR"} - herrs
            row["c2e"] = {"H_errors": sorted(c for c, _ in herrs), "H_converged": r3.converged,
                          "H_findings": [(f.severity, f.code, f.step_id, f.message[:150]) for f in hrep.findings],
                          "N_detected": any(sid in patch for _, sid in new), "N_new": sorted(new),
                          "N_kind": AE.KIND.get(key, "")}
        muts = []
        for bname, segs, cleanrep in bases:
            clean_errs = {(f.code, f.step_id) for f in cleanrep.findings if f.severity == "ERROR"}
            for op in ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M10", "M11"):
                if bname != "C1" and op in ("M9", "M10", "M11"): continue
                m = mutate(op, segs, spec) if op in ("M1","M2","M3","M4","M5","M6","M7","M8") else mutate_sem(op, segs, spec)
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
    if audit:  # blind annotation sheet: no verifier verdicts in it
        random.Random(seed + 11).shuffle(audit)
        with open(sys.argv[3].replace(".json", "_audit_blind.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(audit[0])); w.writeheader(); w.writerows(audit)
    print(len(rows), "rows ->", sys.argv[3])

if __name__ == "__main__":
    main()
