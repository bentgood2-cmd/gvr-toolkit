import json, sys, math
from collections import defaultdict
rows = json.load(open(sys.argv[1]))
def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'),)*2
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-h)/d, (c+h)/d)
by = defaultdict(list)
for r in rows: by[r["cond"]].append(r)
order = ["H","N1","N2","N3","N4"]+[f"S{i}" for i in range(1,13)]
print(f"{'cond':5} {'n':>3} {'detect':>7} {'95%CI':>13} {'conv':>5} {'crash':>5} {'fb':>3} {'it(mean)':>8} {'kern':>4}")
for c in order:
    rs = by.get(c, [])
    if not rs: continue
    k = sum(r["detected"] for r in rs); n = len(rs); lo, hi = wilson(k, n)
    its = [r["iterations"] for r in rs if r["iterations"] is not None]
    print(f"{c:5} {n:3} {k:3}/{n:<3} [{lo:.2f},{hi:.2f}] {sum(r['converged'] for r in rs):5} {sum(bool(r['crash']) for r in rs):5} {sum(r['used_fallback'] for r in rs):3} {sum(its)/max(1,len(its)):8.2f} {sum(r['kernel_verified'] for r in rs):4}")
probs = [r for r in rows if r["protocol_problems"]]
print("protocol problems:", len(probs))
