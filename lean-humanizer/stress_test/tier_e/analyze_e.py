import json, math, statistics, sys
from collections import Counter, defaultdict
def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-h)/d, (c+h)/d
def fmt(k, n): lo, hi = wilson(k, n); return f"{k}/{n} = {100*k/max(n,1):.1f}% [{100*lo:.1f}, {100*hi:.1f}]"
rows = json.load(open(sys.argv[1])); N = len(rows)
pe = [r for r in rows if "parse_error" in r]; ec = [r for r in rows if "engine_crash" in r]
ok = [r for r in rows if "c1_converged" in r]
print(f"theorems: {N}")
print("P-A1 parser exceptions:", fmt(len(pe), N))
print("     engine crashes:", fmt(len(ec), N))
print("P-A2 theorems with STEP_UNALIGNED:", fmt(sum(r["unaligned"] > 0 for r in ok), len(ok)))
print("P-A3 converged:", fmt(sum(r["c1_converged"] for r in ok), len(ok)), " kernel_verified:", fmt(sum(r["kernel_verified"] for r in ok), len(ok)))
print("P-A4 C1 false reject (ERROR at it0 on deterministic narration):", fmt(sum(bool(r["c1_clean_errors"]) for r in ok), len(ok)))
c2 = [r for r in ok if "c2" in r]
print("P-A5 C2 false reject:", fmt(sum(bool(r["c2"]["it0_errors"]) for r in c2), len(c2)), " C2 with warnings:", sum(bool(set(r['c2']['it0']) - set(r['c2']['it0_errors'])) for r in c2))
ms = defaultdict(list)
for r in ok:
    for m in r["mutations"]: ms[(m["base"], m["op"])].append(m)
for base in ("C1", "C2"):
    for op in ("M1","M2","M3","M4","M5","M6","M7","M8","M9","M10","M11"):
        L = ms.get((base, op), [])
        if not L: continue
        extra = ""
        if op == "M1": extra = f" | ERR+WARN {fmt(sum(m['hit'] or m['warn_hit'] for m in L), len(L))} | strict {fmt(sum(m['strict_hit'] for m in L), len(L))}"
        print(f"P-A6/7 {base} {op}: {fmt(sum(m['hit'] for m in L), len(L))}{extra}")
t = [r["c1_time"] for r in ok]; la = [r["c1_launches"] for r in ok]
print(f"P-A8 wall/run median {statistics.median(t):.2f}s mean {statistics.mean(t):.2f}s p95 {sorted(t)[int(.95*len(t))-1]:.2f}s | launches mean {statistics.mean(la):.2f} max {max(la)}")
print("parse errors:", Counter(r["parse_error"][:70] for r in pe).most_common(8))
print("C1 clean errors:", Counter(c for r in ok for c in r["c1_clean_errors"]).most_common())
llm = [r for r in ok if "c2" in r and "final_narrative" in r["c2"]]
if llm:
    rej = sum(bool(r["c2"]["it0_errors"]) for r in llm)
    print("P-B6 LLM first outputs rejected by verifier:", fmt(rej, len(llm)),
          "| converged:", fmt(sum(r["c2"]["converged"] for r in llm), len(llm)),
          "| used deterministic fallback:", sum(r["c2"]["used_fallback"] for r in llm),
          "| median LLM run", f"{statistics.median(r['c2']['time'] for r in llm):.1f}s")
    print("     first-output error codes:", Counter(c for r in llm for c in r["c2"]["it0_errors"]).most_common())

c2e = [r for r in ok if "c2e" in r]
if c2e:
    print("P-E6 C2 honest false reject:", fmt(sum(bool(r["c2e"]["H_errors"]) for r in c2e), len(c2e)))
    print("P-E7 C2 naturalistic semantic errors detected:", fmt(sum(r["c2e"]["N_detected"] for r in c2e), len(c2e)))
    for r in c2e: print("   ", r["name"][:40], "|", r["c2e"]["N_kind"], "| detected" if r["c2e"]["N_detected"] else "| missed", r["c2e"]["N_new"][:3], "| H errors:", r["c2e"]["H_errors"])
