"""GVR live: a model proposes fixes for real QuixBugs bugs; gvr verifies, gates and triages
them in a sandbox, streaming each step to the browser.

    ANTHROPIC_API_KEY=... uvicorn server:app --port 8000

Modes, always shown to the viewer:
  live      - a real model call per attempt (needs ANTHROPIC_API_KEY)
  recorded  - the 2026-12-08 recording, replayed (no key, or a rate/budget limit was hit)
  offline   - GVR_FAKE_MODEL=1: the recorded fix is fed through the full live pipeline (for testing)
"""
from __future__ import annotations
import json, os, queue, threading, time
from collections import defaultdict, deque
from datetime import date
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse

from gvr import ReferenceVerifier, Verdict, Verifier, repair, clopper_pearson, __version__
from gvr.llm import LLMGenerator, anthropic_complete
from programs import PROGRAMS, mutants, _inputs
from sandbox import run_many

HERE = Path(__file__).resolve().parent
RECORDED = {r["program"]: r for r in json.loads((HERE / "recorded_runs.json").read_text())["runs"]}
PER_IP_PER_HOUR = int(os.environ.get("GVR_PER_IP_PER_HOUR", "4"))
DAILY_CAP = int(os.environ.get("GVR_DAILY_CAP", "150"))
ATTEMPTS = int(os.environ.get("GVR_ATTEMPTS", "3"))

app = FastAPI(title="GVR live")
_hits: dict = defaultdict(deque)
_day = {"date": date.today(), "runs": 0}
_lock = threading.Lock()


def _allow(ip: str) -> tuple[bool, str]:
    now = time.time()
    with _lock:
        if _day["date"] != date.today():
            _day.update(date=date.today(), runs=0)
        q = _hits[ip]
        while q and now - q[0] > 3600:
            q.popleft()
        if _day["runs"] >= DAILY_CAP:
            return False, "today's live budget is used up"
        if len(q) >= PER_IP_PER_HOUR:
            return False, f"live runs are limited to {PER_IP_PER_HOUR} per hour per visitor"
        q.append(now); _day["runs"] += 1
        return True, ""


class SandboxVerifier(Verifier):
    """Exact comparison with trusted expected outputs; candidates run only in the sandbox."""
    def __init__(self, prog, inputs, expected, tier):
        self.prog, self.inputs, self.expected, self.tier = prog, inputs, expected, tier

    def outcomes(self, sources):
        return run_many(self.prog.name, sources, self.inputs)

    def judge(self, row) -> Verdict:
        for inp, (status, val), exp in zip(self.inputs, row, self.expected):
            if status != "ok":
                return Verdict(False, f"{val} on {inp!r}", inp)
            if json.loads(json.dumps(val)) != json.loads(json.dumps(exp)):
                return Verdict(False, f"returns {val!r} on {inp!r}, expected {exp!r}", inp)
        if len(row) < len(self.inputs):          # truncated row with no error seen: treat as failure
            return Verdict(False, "incomplete run", self.inputs[len(row)] if row else None)
        return Verdict(True, f"passed all {len(self.inputs)}")

    def check(self, candidate) -> Verdict:
        return self.judge(self.outcomes([candidate])[0])


def _fake_complete(prog):
    """Offline test model: returns the recorded AI fix (last exact match of the bug line)."""
    rec, lines = RECORDED[prog.name], prog.buggy.splitlines()
    i = max(j for j, l in enumerate(lines) if l.strip() == rec["bug_line"])
    lines[i] = lines[i][:len(lines[i]) - len(lines[i].lstrip())] + rec["ai_fix_line"]
    code = "\n".join(lines)
    return lambda system, messages: f"```python\n{code}\n```\n(offline: the recorded fix)"


def pipeline(name: str, mode: str):
    """Yield events: dicts with a 'step' key. Runs in a worker thread."""
    prog = PROGRAMS[name]
    t_in, t_exp = [a for a, _ in prog.tests], [o for _, o in prog.tests]
    d_in = prog.diff_inputs; d_exp = prog.expected(d_in)
    V_t = SandboxVerifier(prog, t_in, t_exp, "benchmark tests")
    V_d = SandboxVerifier(prog, d_in, d_exp, "300 comparisons")
    yield {"step": "start", "program": name, "mode": mode, "gvr": __version__, "buggy": prog.buggy, "spec": prog.spec[:600]}
    b_t, b_d = V_t.check(prog.buggy), V_d.check(prog.buggy)
    yield {"step": "baseline", "tests": [b_t.ok, b_t.detail], "diff": [b_d.ok, b_d.detail]}

    events: "queue.Queue" = queue.Queue()
    complete = _fake_complete(prog) if mode == "offline" else anthropic_complete()
    gen = LLMGenerator(name, prog.spec, complete, attempts=ATTEMPTS,
                       on_reply=lambda k, text, code: events.put({"step": "proposal", "attempt": k, "code": code,
                                                                   "note": text.split("```")[-1].strip()[:300]}))

    class Both(Verifier):                         # a fix must pass the benchmark tests AND the comparisons
        def check(self, c):
            if c == prog.buggy:                   # repair() re-checks the baseline; reuse it, don't re-emit
                return b_t if not b_t.ok else b_d
            v1 = V_t.check(c)
            v2 = V_d.check(c) if v1.ok else Verdict(False, "skipped (tests failed)")
            events.put({"step": "verdict", "tests": [v1.ok, v1.detail], "diff": [v2.ok, v2.detail]})
            return v2 if v1.ok else v1

    box = {}
    th = threading.Thread(target=lambda: box.update(res=repair(prog.buggy, gen, Both(), budget=ATTEMPTS)), daemon=True)
    th.start()
    while th.is_alive() or not events.empty():
        try:
            yield events.get(timeout=0.25)
        except queue.Empty:
            pass
    res = box.get("res")
    if not res or not res.fixed:
        yield {"step": "done", "fixed": False, "summary": f"no accepted fix in {ATTEMPTS} attempts; escalate to a human"}
        return
    fix = res.candidate
    muts = mutants(fix)
    yield {"step": "gate_start", "mutants": len(muts)}
    srcs = [m for _, m in muts]
    ot, od = (V_t.outcomes(srcs), V_d.outcomes(srcs)) if srcs else ([], [])
    surv_t = [i for i, row in enumerate(ot) if V_t.judge(row).ok]
    surv_d = [i for i, row in enumerate(od) if V_d.judge(row).ok]
    s_in = t_in + _inputs(name, 3000)                 # triage oracle: tests + 3000 comparisons
    V_s = SandboxVerifier(prog, s_in, prog.expected(s_in), "strong")
    union = sorted(set(surv_t) | set(surv_d))
    gaps = {i for i, row in zip(union, V_s.outcomes([srcs[i] for i in union])) if not V_s.judge(row).ok} if union else set()
    for label, V, surv in (("benchmark tests", V_t, surv_t), ("300 comparisons", V_d, surv_d)):
        k, n = len(muts) - len(surv), len(muts)
        yield {"step": "gate", "verifier": label, "killed": k, "total": n,
               "decision": "AUTO_MERGE" if not surv else "ESCALATE",
               "ci95": clopper_pearson(k, n) if n else None,
               "real_gaps": sum(i in gaps for i in surv), "equivalent": sum(i not in gaps for i in surv),
               "gap_examples": [next((l.strip() for l in srcs[i].splitlines() if l not in fix.splitlines()), "") for i in surv if i in gaps][:2]}
    yield {"step": "done", "fixed": True, "fix": fix,
           "summary": "merge" if not (set(surv_t) | set(surv_d)) & gaps else "fix verified; tests leave real gaps, escalate for review"}


def recorded_events(name: str, why: str):
    r = RECORDED[name]
    yield {"step": "start", "program": name, "mode": "recorded", "why": why, "buggy": PROGRAMS[name].buggy}
    yield {"step": "baseline", "tests": r["baseline"]["benchmark_tests"], "diff": r["baseline"]["differential_300"]}
    yield {"step": "proposal", "attempt": 1, "code": None, "fix_line": r["ai_fix_line"], "note": r["ai_reasoning"]}
    yield {"step": "verdict", "tests": r["candidate"]["benchmark_tests"], "diff": r["candidate"]["differential_300"]}
    for label, g in (("benchmark tests", r["gate_benchmark_tests"]), ("300 comparisons", r["gate_differential"])):
        yield {"step": "gate", "verifier": label, **{k: g.get(k) for k in ("killed", "total", "decision", "real_gaps", "equivalent")},
               "ci95": clopper_pearson(g["killed"], g["total"]), "gap_examples": g.get("gap_examples", [])}
    yield {"step": "done", "fixed": True, "summary": "recorded run (2026-12-08)"}


@app.get("/")
def index():
    return FileResponse(HERE / "static" / "index.html")


@app.get("/api/programs")
def programs():
    return JSONResponse([{"name": n, "buggy": p.buggy, "spec": p.spec[:400]} for n, p in PROGRAMS.items()])


@app.get("/api/repair")
def api_repair(program: str, request: Request):
    if program not in PROGRAMS:
        return JSONResponse({"error": "unknown program"}, status_code=404)
    if os.environ.get("GVR_FAKE_MODEL") == "1":
        events = pipeline(program, "offline")
    elif not os.environ.get("ANTHROPIC_API_KEY"):
        events = recorded_events(program, "this server has no model key configured")
    else:
        ok, why = _allow(request.client.host if request.client else "?")
        events = pipeline(program, "live") if ok else recorded_events(program, why)

    def sse():
        try:
            for ev in events:
                yield f"data: {json.dumps(ev, default=str)}\n\n"
        except Exception as e:                       # never leave the viewer hanging
            yield f"data: {json.dumps({'step': 'error', 'message': type(e).__name__})}\n\n"
    return StreamingResponse(sse(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})
