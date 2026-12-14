import json, math, statistics, sys
from collections import Counter, defaultdict
def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-h)/d, (c+h)/d
def fmt(k, n): lo, hi = wilson(k, n); return f"{k}/{n} = {100*k/max(n,1):.1f}% [{100*lo:.1f}, {100*hi:.1f}]"
rows = json.load(open(sys.argv[1])); ok = [r for r in rows if "c1_converged" in r]
print(f"theorems {len(rows)} | parse errors {sum('parse_error' in r for r in rows)} | crashes {sum('engine_crash' in r for r in rows)} | STEP_UNALIGNED {sum(r['unaligned'] > 0 for r in ok)}")
print("P-G1 C1 false reject:", fmt(sum(bool(r["c1_clean_errors"]) for r in ok), len(ok)), "| converged:", fmt(sum(r["c1_converged"] for r in ok), len(ok)),
      "| Lean kernel:", fmt(sum(r["lean_kernel"] for r in ok), len(ok)), "| both kernels:", fmt(sum(r["kernel_verified"] for r in ok), len(ok)))
print("     C1 clean errors:", Counter(c for r in ok for c in r["c1_clean_errors"]).most_common())
M = defaultdict(list)
for r in ok:
    for m in r["mutations"]: M[m["op"]].append(m)
for op in sorted(M, key=lambda o: int(o[1:])):
    L = M[op]; extra = f" | error+warning {fmt(sum(m['hit'] or m['warn_hit'] for m in L), len(L))}" if op == "M1" else ""
    print(f"P-G2 {op}: {fmt(sum(m['hit'] for m in L), len(L))}{extra}")
c2 = [r for r in ok if "c2" in r]
print("P-G3 C2 honest false reject:", fmt(sum(bool(r["c2"]["H_errors"]) for r in c2), len(c2)))
print("P-G4 C2 planted errors caught (ERROR):", fmt(sum(r["c2"]["N_detected"] for r in c2), len(c2)))
for r in c2: print("    ", r["name"][:42], "|", r["c2"]["N_kind"], "|", "caught" if r["c2"]["N_detected"] else "missed", r["c2"]["N_new"][:3], "| H errors:", r["c2"]["H_errors"])
lean_ok = [r for r in ok if r["lean_kernel"]]
acc = [r for r in lean_ok if (r["second_kernel"] or {}).get("verdict") == "accepted"]
print("P-G5 second kernel accepts:", fmt(len(acc), len(lean_ok)), "| replay identical:", fmt(sum(r["S0"]["same"] for r in ok), len(ok)))
for r in lean_ok:
    if r not in acc: print("     not accepted:", r["name"], (r["second_kernel"] or {}).get("verdict"), (r["second_kernel"] or {}).get("detail", "")[:150])
t = [r["c1_time"] for r in ok]; s = [r["second_kernel"]["seconds"] for r in lean_ok if r.get("second_kernel")]
print(f"P-G6 C1 run incl. second kernel: median {statistics.median(t):.2f}s mean {statistics.mean(t):.2f}s p95 {sorted(t)[int(.95*len(t))-1]:.2f}s | second kernel median {statistics.median(s):.2f}s")
