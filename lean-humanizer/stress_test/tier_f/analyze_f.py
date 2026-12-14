import json, math, statistics, sys
from collections import Counter, defaultdict
def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-h)/d, (c+h)/d
def fmt(k, n): lo, hi = wilson(k, n); return f"{k}/{n} = {100*k/max(n,1):.1f}% [{100*lo:.1f}, {100*hi:.1f}]"
rows = json.load(open(sys.argv[1]))
ok = [r for r in rows if "c1_converged" in r]
print(f"theorems: {len(rows)} | parse errors {sum('parse_error' in r for r in rows)} | crashes {sum('engine_crash' in r for r in rows)}")
lean_ok = [r for r in ok if r["lean_kernel"]]
acc = [r for r in lean_ok if (r["second_kernel"] or {}).get("verdict") == "accepted"]
print("P-F1 second kernel accepts Lean-accepted proofs:", fmt(len(acc), len(lean_ok)))
for r in lean_ok:
    if r not in acc: print("     not accepted:", r["name"], (r["second_kernel"] or {}).get("verdict"), (r["second_kernel"] or {}).get("detail", "")[:160])
k1 = [r for r in ok if r.get("K1") in ("rejected", "accepted")]
print("P-F2 K1 tampered proof term rejected:", fmt(sum(r["K1"] == "rejected" for r in k1), len(k1)),
      "| n/a:", sum(r.get("K1") == "n/a" for r in ok), "| errors:", sum(r.get("K1") == "error" for r in ok))
k2 = [r for r in ok if "K2" in r and "error" not in r["K2"]]
print("     K2 custom axiom, certificate withheld:", fmt(sum(not r["K2"]["converged"] and not r["K2"]["kernel_verified"] for r in k2), len(k2)),
      "| second kernel alone rejects:", fmt(sum(r["K2"]["second_kernel_direct"] == "rejected" for r in k2), len(k2)))
s0 = [r for r in ok if "S0" in r]
print("P-F3 S0 offline replay reproduces live verdict:", fmt(sum(r["S0"]["same"] for r in s0), len(s0)), "| misses>0:", sum(r["S0"]["misses"] > 0 for r in s0))
M = defaultdict(list)
for r in ok:
    for m in r.get("mutations", []): M[m["op"]].append(m)
allm = [m for L in M.values() for m in L]
print("P-F4 unsound offline passes:", fmt(sum(m["unsound_pass"] for m in allm), len(allm)))
for op in sorted(M, key=lambda o: int(o[1:])):
    L = M[op]; lh = sum(m["live_hit"] for m in L); oh = sum(m["offline_hit"] for m in L)
    print(f"     {op}: live {fmt(lh, len(L))} | offline {fmt(oh, len(L))} | offline≥live per item: {all(m['offline_hit'] or not m['live_hit'] for m in L)}")
skt = [r["second_kernel"]["seconds"] for r in lean_ok if r.get("second_kernel")]
rt = [r["S0"]["time"] for r in s0]
print(f"P-F5 second kernel median {statistics.median(skt):.2f}s (mean {statistics.mean(skt):.2f}, max {max(skt):.1f}) | replay median {statistics.median(rt)*1000:.1f} ms (max {max(rt)*1000:.0f} ms)")
print("     declarations checked: median", statistics.median(r["second_kernel"]["declarations"] for r in acc) if acc else "-",
      "max", max((r["second_kernel"]["declarations"] for r in acc), default="-"), "| snapshot size median",
      statistics.median(r["snapshot_bytes"] for r in ok) // 1024, "KiB")
print("P-F6 C1 false reject:", fmt(sum(bool(r["c1_clean_errors"]) for r in ok), len(ok)), "| converged:", fmt(sum(r["c1_converged"] for r in ok), len(ok)),
      "| kernel (both):", fmt(sum(r["kernel_verified"] for r in ok), len(ok)), "| Lean kernel:", fmt(len(lean_ok), len(ok)))
print("     C1 clean errors:", Counter(c for r in ok for c in r["c1_clean_errors"]).most_common())
