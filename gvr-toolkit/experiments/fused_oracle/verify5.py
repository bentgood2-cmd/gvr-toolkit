"""Study 5 reference check: every reference evaluated at 60 and at 150 digits must agree to 1e-25 relative
on the edge points and 300 full-domain points (this catches cancellation inside the references)."""
import random, mpmath as mp
from problems5 import P
bad = []
for p in P:
    rng = random.Random(77); pts = list(p["edge"]) + list(p["examples"]) + [p["full"](rng) for _ in range(300)]
    worst = 0
    for pt in pts:
        with mp.workdps(60): a = p["ref"](*pt)
        with mp.workdps(150): b = p["ref"](*pt)
        if b == 0: continue
        worst = max(worst, float(abs(a - b) / abs(b)))
    print(f"{p['name']:18s} worst 60-vs-150-digit disagreement {worst:.1e}")
    if worst > 1e-25: bad.append(p["name"])
print("ALL REFERENCES STABLE" if not bad else f"UNSTABLE: {bad}")
