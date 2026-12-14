"""Usage: python3 kappa_q.py rater_A.csv rater_B.csv audit_key.json
Cohen's kappa, then the pre-registered audit predictions on items both raters agree on."""
import csv, json, math, sys
from collections import Counter
def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-h)/d, (c+h)/d
def fmt(k, n): lo, hi = wilson(k, n); return f"{k}/{n} = {100*k/max(n,1):.1f}% [{100*lo:.1f}, {100*hi:.1f}]"
def load(p): return {r["item"]: (r["faithful_Y_N"] or "").strip().upper()[:1] for r in csv.DictReader(open(p, encoding="utf-8"))}
a, b, key = load(sys.argv[1]), load(sys.argv[2]), json.load(open(sys.argv[3]))
items = [i for i in key if a.get(i) in ("Y", "N") and b.get(i) in ("Y", "N")]
po = sum(a[i] == b[i] for i in items) / len(items)
pa, pb = Counter(a[i] for i in items), Counter(b[i] for i in items)
pe = sum(pa[c] / len(items) * pb[c] / len(items) for c in "YN")
print(f"rated by both: {len(items)}/{len(key)} | agreement {po:.3f} | Cohen's kappa {(po - pe) / (1 - pe) if pe < 1 else 1.0:.3f}")
agreed = {i: a[i] for i in items if a[i] == b[i]}
cert = [agreed[i] for i in agreed if "certified" in key[i]["conditions"]]
flag = [agreed[i] for i in agreed if "first" in key[i]["conditions"] and key[i]["verifier_errors_first"]]
clean = [agreed[i] for i in agreed if "first" in key[i]["conditions"] and not key[i]["verifier_errors_first"]]
print("P-Q3 steps of certified narrations judged faithful:", fmt(cert.count("Y"), len(cert)), "(predicted ≥ 90%)")
print("P-Q4 first-answer steps the verifier flagged, judged unfaithful:", fmt(flag.count("N"), len(flag)), "(predicted ≥ 60%)")
print("P-Q5 first-answer steps the verifier passed, judged unfaithful (misses):", fmt(clean.count("N"), len(clean)), "(reported)")
