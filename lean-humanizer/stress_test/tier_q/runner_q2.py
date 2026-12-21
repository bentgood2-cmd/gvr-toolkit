"""Tier Q runner: the deployment LLM (qwen2.5-coder:7b via Ollama) through the GVR loop, on fresh Mathlib theorems.
runner_q2.py = runner_q.py + resume (AMENDMENT_Q2): theorems already in <out.json> are skipped, each theorem's
audit items are stored in its row, and LH_STOP_AFTER (seconds) stops before starting a new theorem once exceeded
(at least one theorem runs per invocation).
The audit CSV is written only when all theorems are done, from the rows in corpus order, so it is identical to
what one uninterrupted runner_q.py run would write.
Usage: python3 -I runner_q2.py <toolkit_src> <out.json>
Env: LH_LEAN_BIN, LH_PROJECT (mathlib4), LH_LLM_ENDPOINT (default http://127.0.0.1:11434/api/chat),
     LH_LLM_MODEL (default qwen2.5-coder:7b), LH_LLM_TIMEOUT (default 300), LH_PREREG (default PREREG_Q.md).
Writes <out.json>, audit_blind.csv (for the human raters) and audit_key.json (kept from the raters)."""
import csv, hashlib, json, os, random, sys, time
sys.path.insert(0, sys.argv[1])
from lean_humanizer import (GenerateVerifyRepairEngine, Lean4ProofParser, Lean4SubprocessChecker,
                            LocalLLMHumanizerBackend, ProofAlignmentVerifier, RecordingCompiler)

LEAN = os.environ.get("LH_LEAN_BIN", "lean")
PROJECT = os.environ.get("LH_PROJECT") or None
ENDPOINT = os.environ.get("LH_LLM_ENDPOINT", "http://127.0.0.1:11434/api/chat")
MODEL = os.environ.get("LH_LLM_MODEL", "qwen2.5-coder:7b")
TIMEOUT = float(os.environ.get("LH_LLM_TIMEOUT", "300"))
STOP_AFTER = float(os.environ.get("LH_STOP_AFTER", "inf"))
SEED = int(hashlib.sha256(open(os.environ.get("LH_PREREG", "PREREG_Q.md"), "rb").read()).hexdigest()[:8], 16)


def seg_dict(x):
    return {"step_id": x.step_id, "tactic": x.tactic, "prose": x.prose, "cited_symbols": list(x.cited_symbols)}


def main():
    surv = json.load(open("survivors.json"))
    rows = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else []
    done = {r["file"] for r in rows}
    t_start, ran = time.perf_counter(), 0
    os.makedirs("snapshots", exist_ok=True)
    for n, sv in enumerate(surv):
        if sv["file"] in done:
            continue
        if ran and time.perf_counter() - t_start > STOP_AFTER:
            print(f"LH_STOP_AFTER reached; {len(rows)}/{len(surv)} done", flush=True)
            return
        audit, ran = [], ran + 1
        print(f"{n}/{len(surv)} {sv['name'][:50]}", flush=True)
        src = open(sv["file"]).read()
        row = {k: sv.get(k) for k in ("file", "name", "family", "length", "source", "path")}
        try:
            spec = Lean4ProofParser().parse(src)
        except Exception as e:
            row["parse_error"] = f"{type(e).__name__}: {e}"[:300]; row["audit"] = []; rows.append(row)
            json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False); continue
        calls = {"n": 0, "bad_json": 0}
        be = LocalLLMHumanizerBackend(endpoint=ENDPOINT, model=MODEL, timeout_sec=TIMEOUT)
        real_post = be.transport

        def post(url, payload, timeout, _p=real_post):
            calls["n"] += 1
            return _p(url, payload, timeout)
        be.transport = post
        first = {}
        orig_gen = be.generate_initial

        def gen(spec_, _o=orig_gen):
            segs = _o(spec_)
            first["segs"] = [seg_dict(x) for x in segs]
            first["fallback"] = be.used_fallback  # True here = the model's first answer was unusable
            return segs
        be.generate_initial = gen
        rec = RecordingCompiler(Lean4SubprocessChecker(lean_bin=LEAN, project_dir=PROJECT, timeout_sec=900),
                                meta={"lean": "4.36.0", "project_rev": "fc4f59e"})
        v = ProofAlignmentVerifier(compiler=rec)
        t = time.perf_counter()
        try:
            res = GenerateVerifyRepairEngine(backend=be, verifier=v).run(src)
        except Exception as e:
            row["engine_crash"] = f"{type(e).__name__}: {e}"[:300]; row["audit"] = []; rows.append(row)
            json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False); continue
        it0 = res.trace[0]
        spec2 = Lean4ProofParser().parse(src); v.prepare(spec2)
        from lean_humanizer import HumanizedSegment as HS
        rep0 = v.verify(spec2, [HS(**x) for x in first.get("segs", [])]) if first.get("segs") else None
        row.update(time=time.perf_counter() - t, llm_calls=calls["n"], converged=res.converged, iterations=res.iterations,
                   kernel_verified=res.kernel_verified, used_fallback=be.used_fallback,
                   first_unusable=bool(first.get("fallback")),
                   first_segments=first.get("segs"), final_segments=[seg_dict(x) for x in res.segments],
                   first_findings=[(f.severity, f.code, f.step_id, f.message[:200]) for f in (rep0.findings if rep0 else [])],
                   first_passed=bool(rep0 and rep0.passed), trace=[tr.finding_codes for tr in res.trace],
                   certificate=res.certificate_sha256, snapshot=res.oracle_snapshot_sha256)
        json.dump(res.oracle_snapshot, open(f"snapshots/{res.oracle_snapshot_sha256}.json", "w"), ensure_ascii=False)
        # Audit items: the model's first narration (every step), and its certified final narration if the model
        # (not the deterministic fallback) produced it. Raters see neither the condition nor the verdict.
        goals = {s.step_id: (s.goals_before or [""])[0] for s in spec2.steps}
        raws = {s.step_id: s.raw for s in spec2.steps}
        err_at = {}
        for sev, code, sid, _ in row["first_findings"]:
            if sev == "ERROR" and sid:
                err_at.setdefault(sid, []).append(code)
        conds = []
        if first.get("segs") and not first.get("fallback"):
            conds.append(("first", first["segs"]))
        if res.converged and not be.used_fallback and not first.get("fallback"):
            conds.append(("certified", row["final_segments"]))
        seen = set()
        for cond, segs in conds:
            for x in segs:
                key = (sv["file"], x["step_id"], x["prose"])
                if key in seen:
                    for a in audit:
                        if (a["file"], a["step_id"], a["prose"]) == key:
                            a["conditions"].append(cond)
                    continue
                seen.add(key)
                audit.append({"file": sv["file"], "theorem": sv["name"], "step_id": x["step_id"], "lean": raws.get(x["step_id"], ""),
                              "goal_before": goals.get(x["step_id"], ""), "prose": x["prose"], "conditions": [cond],
                              "verifier_errors_first": err_at.get(x["step_id"], []) if cond == "first" else []})
        row["audit"] = audit
        rows.append(row)
        json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    order = {sv["file"]: i for i, sv in enumerate(surv)}
    rows.sort(key=lambda r: order[r["file"]])
    json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    audit = [a for r in rows for a in r.get("audit", [])]
    rng = random.Random(SEED + 11); rng.shuffle(audit)
    for i, a in enumerate(audit):
        a["item"] = f"Q{i:04d}"
    with open("audit_blind.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "theorem", "lean_step", "goal_before", "prose", "faithful_Y_N", "notes"])
        for a in audit:
            w.writerow([a["item"], a["theorem"], a["lean"], a["goal_before"], a["prose"], "", ""])
    json.dump({a["item"]: {k: a[k] for k in ("file", "step_id", "conditions", "verifier_errors_first")} for a in audit},
              open("audit_key.json", "w"), indent=1, ensure_ascii=False)
    print(len(rows), "rows ->", sys.argv[2], "|", len(audit), "audit items -> audit_blind.csv (key: audit_key.json)")


if __name__ == "__main__":
    main()
