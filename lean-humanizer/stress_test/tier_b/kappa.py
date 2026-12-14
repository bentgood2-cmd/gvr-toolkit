"""Cohen's kappa between two annotators' copies of the blind audit CSV, then the verifier-vs-human table.
Usage: python3 kappa.py annotator_A.csv annotator_B.csv results_held.json"""
import csv, json, sys
from collections import Counter
def load(p): return {(r["file"], r["step_id"]): r["faithful_Y_N"].strip().upper()[:1] for r in csv.DictReader(open(p))}
a, b = load(sys.argv[1]), load(sys.argv[2])
keys = [k for k in a if k in b and a[k] in "YN" and b[k] in "YN" and a[k] and b[k]]
po = sum(a[k] == b[k] for k in keys) / len(keys)
pa, pb = Counter(a[k] for k in keys), Counter(b[k] for k in keys)
pe = sum(pa[c] / len(keys) * pb[c] / len(keys) for c in "YN")
kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
print(f"items={len(keys)} agreement={po:.3f} kappa={kappa:.3f}  (pre-registered threshold 0.6)")
agreed = {k: a[k] for k in keys if a[k] == b[k]}
rows = json.load(open(sys.argv[3]))
accepted = {r["file"] for r in rows if "c2" in r and r["c2"].get("verifier_accepts_first_output")}
acc = [v for (f, s), v in agreed.items() if f in accepted]
print(f"P-B7 steps in verifier-accepted narratives judged unfaithful: {acc.count('N')}/{len(acc)}")
