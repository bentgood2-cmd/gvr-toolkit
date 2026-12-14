"""Benchmark: Lean process launches and wall time per engine run (deterministic backend, real Lean)."""
import glob, subprocess, sys, time, statistics
sys.path.insert(0, sys.argv[1])
import lean_humanizer.repl as R
from lean_humanizer import GenerateVerifyRepairEngine, Lean4SubprocessChecker, ProofAlignmentVerifier
calls = {"n": 0}
real = subprocess.run
def counting(*a, **k):
    calls["n"] += 1; return real(*a, **k)
R.subprocess.run = counting
srcs = sorted(glob.glob("corpus/*.lean") + glob.glob("corpus2/*.lean") + glob.glob("corpus3/*.lean"))
times, launches, conv, kern = [], [], 0, 0
for f in srcs:
    ck = Lean4SubprocessChecker(lean_bin="/tmp/lean-4.36.0-linux/bin/lean", timeout_sec=120)
    eng = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=ck))
    calls["n"] = 0; t = time.perf_counter()
    r = eng.run(open(f).read())
    times.append(time.perf_counter() - t); launches.append(calls["n"]); conv += r.converged; kern += r.kernel_verified
print(f"{sys.argv[2]}: n={len(srcs)} converged={conv} kernel_verified={kern} "
      f"launches/run mean={statistics.mean(launches):.2f} max={max(launches)} "
      f"wall/run median={statistics.median(times):.2f}s mean={statistics.mean(times):.2f}s total={sum(times):.1f}s")
