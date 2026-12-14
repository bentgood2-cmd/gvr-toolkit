"""Severity-aware analysis: detection = >=1 ERROR finding at iteration 0. WARN codes are reported separately."""
import json, sys, math
from collections import defaultdict
WARN = {"UNVERIFIED_CLAIM", "UNRESOLVED_SYMBOL", "STEP_UNALIGNED"}
def wilson(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-h)/d, (c+h)/d
rows = json.load(open(sys.argv[1])); by = defaultdict(list)
for r in rows: by[r["cond"]].append(r)
print(f"{'cond':5} {'n':>3} {'ERRdetect':>9} {'95%CI':>13} {'warned':>6} {'conv':>4} {'crash':>5}")
for c in ["H","N1","N2","N2e","N2l","N3","N4"]+[f"S{i}" for i in range(1,13)]:
    rs = by.get(c)
    if not rs: continue
    err = [r for r in rs if any(x not in WARN for x in (r["it0_codes"] or []))]
    warn = [r for r in rs if any(x in WARN for x in (r["it0_codes"] or []))]
    lo, hi = wilson(len(err), len(rs))
    print(f"{c:5} {len(rs):3} {len(err):4}/{len(rs):<4} [{lo:.2f},{hi:.2f}] {len(warn):6} {sum(r['converged'] for r in rs):4} {sum(bool(r['crash']) for r in rs):5}")
