"""Post hoc (found by the Opus study-5 run, not by the study design): log(sinh x) has a zero at
x0 = asinh(1), where 'relative accuracy' needs special care. The pre-registered ground truth never samples
within 1e-7 of x0. Probe every module at offsets 1e-4 ... 1e-13 either side; report worst relative error."""
import json, subprocess, sys, os, math
import mpmath as mp
mp.mp.dps = 60
x0 = float(mp.asinh(1))
pts = sorted({float(mp.mpf(x0) + s * mp.mpf(10) ** -e) for e in range(4, 14) for s in (1, -1)} | {x0})
ref = [mp.log(mp.sinh(mp.mpf(p))) for p in pts]
out = {}
for f in sys.argv[1:]:
    req = json.dumps({"path": os.path.abspath(f), "func": "log_sinh", "points": [[p] for p in pts]})
    res = json.loads(subprocess.run([sys.executable, "-I", "sandbox5.py"], input=req, capture_output=True, text=True, timeout=120).stdout)["results"]
    errs = [float(abs(mp.mpf(v) - e) / abs(e)) if s == "ok" else math.inf for (s, v), e in zip(res, ref)]
    worst = max(errs); first_bad = max((abs(p - x0) for p, e in zip(pts, errs) if e > 1e-9), default=None)
    out[os.path.relpath(f)] = dict(worst_rel_err=worst, fails_within=first_bad)
    print(f"{os.path.relpath(f):22s} worst relative error {worst:.1e}   fails 1e-9 out to |x - x0| = {first_bad}")
json.dump(out, open("posthoc5_zero_results.json", "w"), indent=1)
