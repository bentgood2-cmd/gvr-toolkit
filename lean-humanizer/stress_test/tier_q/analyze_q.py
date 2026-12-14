import json, math, statistics, sys
from collections import Counter
def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-h)/d, (c+h)/d
def fmt(k, n): lo, hi = wilson(k, n); return f"{k}/{n} = {100*k/max(n,1):.1f}% [{100*lo:.1f}, {100*hi:.1f}]"
rows = json.load(open(sys.argv[1])); ok = [r for r in rows if "converged" in r]
print(f"theorems {len(rows)} | parse errors {sum('parse_error' in r for r in rows)} | engine crashes {sum('engine_crash' in r for r in rows)}")
print("P-Q1 engine crashes:", fmt(sum('engine_crash' in r for r in rows), len(rows)))
usable = [r for r in ok if not r["first_unusable"]]
print("     first answer usable (valid JSON, right steps):", fmt(len(usable), len(ok)))
print("     first answer accepted by the verifier:", fmt(sum(r["first_passed"] for r in usable), len(usable)))
own = [r for r in ok if r["converged"] and not r["used_fallback"] and not r["first_unusable"]]
print("P-Q2 certified with the model's own text (no fallback):", fmt(len(own), len(ok)))
print("     certified after fallback to the rule-based narrator:", fmt(sum(r["converged"] and (r["used_fallback"] or r["first_unusable"]) for r in ok), len(ok)))
print("     not converged:", fmt(sum(not r["converged"] for r in ok), len(ok)), "| kernel verified:", fmt(sum(r["kernel_verified"] for r in ok), len(ok)))
print("     first-answer error codes:", Counter(c for r in usable for s, c, _, _ in r["first_findings"] if s == "ERROR").most_common(12))
print(f"     time per theorem: median {statistics.median(r['time'] for r in ok):.0f}s | LLM calls median {statistics.median(r['llm_calls'] for r in ok)}")
