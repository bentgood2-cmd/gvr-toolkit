"""P5: Lean launches + wall time per engine run with the honest LLM outputs (HELD-3), v3 vs v4, warm caches."""
import sys, json, time, statistics, subprocess
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, ".")
import lean_humanizer.repl as R
from lean_humanizer import GenerateVerifyRepairEngine, Lean4SubprocessChecker, LocalLLMHumanizerBackend, ProofAlignmentVerifier
import authored_outputs3 as A
n = {"c": 0}; real = subprocess.run
def cnt(cmd, *a, **k):
    if "--version" not in cmd: n["c"] += 1
    return real(cmd, *a, **k)
R.subprocess.run = cnt
L, T, kv = [], [], 0
for tid in sorted(A.H):
    seg = A.H[tid]
    be = LocalLLMHumanizerBackend(transport=lambda u, p, t, seg=seg: {"message": {"content": json.dumps({"segments": seg})}})
    ck = Lean4SubprocessChecker(lean_bin="/tmp/lean-4.36.0-linux/bin/lean", timeout_sec=120)
    n["c"] = 0; t = time.perf_counter()
    r = GenerateVerifyRepairEngine(backend=be, verifier=ProofAlignmentVerifier(compiler=ck)).run(open(f"corpus3/{tid}.lean").read())
    T.append(time.perf_counter() - t); L.append(n["c"]); kv += r.kernel_verified
print(f"{sys.argv[2]}: kernel_verified={kv}/8 launches/run={statistics.mean(L):.2f} (per-run {L}) wall/run median={statistics.median(T):.2f}s")
