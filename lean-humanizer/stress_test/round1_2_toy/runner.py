"""Runs the experiment. Usage: python3 -I runner.py <toolkit_src> <split: DEV|HELD|ALL> <out.json> [port] [repairs.json]"""
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, HERE)
from lean_humanizer import (GenerateVerifyRepairEngine, Lean4SubprocessChecker, LocalLLMHumanizerBackend,
                            ProofAlignmentVerifier)
import authored_outputs as A
import faults

SPLIT = {"DEV": ["T05", "T06", "T08", "T09", "T10", "T12"], "HELD": ["T01", "T02", "T03", "T04", "T07", "T11"]}
SPLIT["ALL"] = sorted(SPLIT["DEV"] + SPLIT["HELD"])
PORT = int(sys.argv[4]) if len(sys.argv) > 4 else 18434
REPAIRS = json.load(open(sys.argv[5])) if len(sys.argv) > 5 and os.path.exists(sys.argv[5]) else {}
LEAN = "/tmp/lean-4.36.0-linux/bin/lean"


def post(path, obj):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    return json.loads(urllib.request.urlopen(req, timeout=10).read())


def scenarios(tid):
    H = A.H[tid]
    yield "H", ("segments", H)
    for cls in ("N1", "N2", "N3", "N4"):
        pm = getattr(A, cls).get(tid)
        if pm:
            yield cls, ("segments", faults.patch(H, pm))
    for op in [f"S{i}" for i in range(1, 13)]:
        r = faults.apply(op, tid, H)
        if r:
            yield op, r


def main():
    verifier = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, strict_binary=True, timeout_sec=120))
    rows = []
    for tid in SPLIT[sys.argv[2]]:
        src = open(os.path.join(HERE, "corpus", f"{tid}.lean")).read()
        for style in ("ollama", "openai"):
            for cond, initial in scenarios(tid):
                if style == "openai" and cond != "H":
                    continue  # envelope coverage: honest outputs over both protocols
                sid = f"{tid}_{cond}_{style}"
                rep = {k: tuple(v) for k, v in REPAIRS.get(sid, {}).items()}
                post("/control", {"scenario": sid, "initial": list(initial), "repairs": rep})
                endpoint = f"http://127.0.0.1:{PORT}" + ("/api/chat" if style == "ollama" else "/v1/chat/completions")
                be = LocalLLMHumanizerBackend(endpoint=endpoint, api_style=style, fallback_after=2, timeout_sec=10)
                eng = GenerateVerifyRepairEngine(backend=be, verifier=verifier, max_repairs=5)
                err = None
                try:
                    res = eng.run(src)
                except Exception as e:  # any crash is a result
                    err, res = f"{type(e).__name__}: {e}", None
                st = post("/stats", {})
                rows.append({
                    "scenario": sid, "tid": tid, "cond": cond, "style": style, "crash": err,
                    "it0_codes": res.trace[0].finding_codes if res else None,
                    "detected": bool(res and res.trace[0].finding_codes),
                    "converged": res.converged if res else False,
                    "iterations": res.iterations if res else None,
                    "llm_calls": st["calls"], "protocol_problems": [p for l in st["log"] for p in l["problems"]],
                    "used_fallback": be.used_fallback, "kernel_verified": res.kernel_verified if res else False,
                    "final_findings": [f.code for f in res.report.findings] if res else None,
                    "narrative": res.final_narrative if res else None,
                })
    json.dump(rows, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
    print(f"{len(rows)} runs -> {sys.argv[3]}")


if __name__ == "__main__":
    main()
