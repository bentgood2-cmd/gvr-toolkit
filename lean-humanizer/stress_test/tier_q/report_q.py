"""Descriptive companion to analyze_q.py (written during the run, not pre-registered; it decides no prediction).

Usage: python3 -I report_q.py held_Q.json shim_requests.jsonl
Prints: per-theorem outcome classes, model-call statistics from the front end's log (prompt length, context overflow,
time per call, finish reasons), and the audit-item counts by condition.
"""
import json
import statistics
import sys
from collections import Counter

rows = json.load(open(sys.argv[1]))
calls = [json.loads(line) for line in open(sys.argv[2])]
# Calls of interrupted attempts (INTERRUPTIONS.md) were discarded with their theorem; leave them out.
import os, re
_intr = os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), "INTERRUPTIONS.md")
discarded = {round(float(x), 4) for x in re.findall(r"\b(1\d{9}\.\d{4})\b", open(_intr).read())} if os.path.exists(_intr) else set()
calls = [c for c in calls if round(c["t"], 4) not in discarded]
print(f"discarded calls (interrupted attempts): {len(discarded)}")
ok = [r for r in rows if "converged" in r]


def cls(r):
    if "engine_crash" in r:
        return "engine crash"
    if "parse_error" in r:
        return "parse error"
    if r["first_unusable"]:
        return "first answer unusable -> rule-based narrator"
    if r["first_passed"]:
        return "first answer certified as is"
    if r["converged"] and not r["used_fallback"]:
        return "certified after model repair"
    if r["converged"]:
        return "model repairs failed -> rule-based narrator certified"
    return "not converged"


print("theorems:", len(rows), "| outcomes:", dict(Counter(cls(r) for r in rows)))
print("by length:", {k: dict(Counter(cls(r) for r in rows if r.get("length") == k)) for k in sorted({r.get("length") for r in rows})})
print("by family:", {k: dict(Counter(cls(r) for r in rows if r.get("family") == k)) for k in sorted({r.get("family") for r in rows})})
good = [c for c in calls if "error" not in c]
pt = [c["prompt_tokens"] for c in good]
ct = [c["completion_tokens"] for c in good]
print(f"model calls logged: {len(calls)} (errors {len(calls) - len(good)}) | per theorem: "
      f"{dict(sorted(Counter(r.get('llm_calls') for r in ok).items()))}")
print(f"prompt tokens: median {statistics.median(pt):.0f}, max {max(pt)}, >= 4096 (context shift truncates): {sum(p >= 4096 for p in pt)}")
print(f"completion tokens: median {statistics.median(ct):.0f}, max {max(ct)} | finish reasons: {dict(Counter(c['finish_reason'] for c in good))}")
print(f"seconds per call: median {statistics.median(c['seconds'] for c in good):.0f}, max {max(c['seconds'] for c in good):.0f}")
print(f"seconds per theorem: median {statistics.median(r['time'] for r in ok):.0f}, max {max(r['time'] for r in ok):.0f}, "
      f"total {sum(r['time'] for r in ok) / 3600:.1f} h")
codes = Counter(c for r in ok if not r["first_unusable"] for s, c, _, _ in r["first_findings"] if s == "ERROR")
print("first-answer ERROR codes:", codes.most_common())
warn = Counter(c for r in ok if not r["first_unusable"] for s, c, _, _ in r["first_findings"] if s == "WARN")
print("first-answer WARN codes:", warn.most_common())
aud = [a for r in rows for a in r.get("audit", [])]
print("audit items:", len(aud), "| by condition:", dict(Counter("+".join(a["conditions"]) for a in aud)),
      "| first-answer items the verifier flagged:", sum(bool(a["verifier_errors_first"]) for a in aud))
