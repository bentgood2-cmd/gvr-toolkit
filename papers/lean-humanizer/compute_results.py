"""Recompute every number in lean-humanizer-paper.md from the raw held-out results in lean-humanizer/stress_test/.
Usage: python3 -I compute_results.py  ->  results.json (read by make_figures.py and check_paper.py)"""
import json, math, os, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(HERE, "..", "..", "lean-humanizer", "stress_test")
TIERS = [  # tier, toolkit, held file, mutation hit key, corpus
    ("A", "0.4.5", "tier_a_core/held_v5.json", "hit", "Lean core"),
    ("B", "0.4.7", "tier_b/held_B.json", "hit", "Mathlib"),
    ("C", "0.4.8", "tier_c/held_C.json", "hit", "Mathlib"),
    ("D", "0.4.9", "tier_d/held_D.json", "hit", "Mathlib"),
    ("E", "0.5.0", "tier_e/held_E.json", "hit", "Mathlib"),
    ("F", "0.5.1", "tier_f/held_F.json", "live_hit", "Mathlib"),
    ("G", "0.5.2", "tier_g/held_G.json", "hit", "Mathlib"),
    ("H", "0.5.3", "tier_h/held_H.json", "hit", "Mathlib"),
]
OPS = ["M%d" % i for i in range(1, 12)]


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0.0, round(100 * (c - h) / d, 1)), min(100.0, round(100 * (c + h) / d, 1))]


def prop(k, n):
    return {"k": k, "n": n, "pct": round(100 * k / n, 1) if n else None, "ci": wilson(k, n)}


out = {"tiers": {}}
for tier, ver, path, key, corpus in TIERS:
    rows = json.load(open(os.path.join(ST, path)))
    ok = [r for r in rows if "c1_converged" in r]
    t = {"toolkit": ver, "corpus": corpus, "n_rows": len(rows), "n": len(ok),
         "parse_errors": sum("parse_error" in r for r in rows), "crashes": sum("engine_crash" in r for r in rows),
         "false_reject": prop(sum(bool(r["c1_clean_errors"]) for r in ok), len(ok)),
         "converged": prop(sum(bool(r["c1_converged"]) for r in ok), len(ok)),
         "kernel": prop(sum(bool(r.get("lean_kernel", r["kernel_verified"])) for r in ok), len(ok)),
         "median_s": round(statistics.median(r["c1_time"] for r in ok), 2),
         "p95_s": round(sorted(r["c1_time"] for r in ok)[int(.95 * len(ok)) - 1], 2), "ops": {}}
    for op in OPS:
        L = [m for r in ok for m in r.get("mutations", []) if m["op"] == op and m.get("base", "C1") == "C1"]
        if L:
            t["ops"][op] = prop(sum(bool(m[key]) for m in L), len(L))
            if op == "M1" and key == "hit":
                t["ops"]["M1_err_or_warn"] = prop(sum(bool(m["hit"] or m.get("warn_hit")) for m in L), len(L))
    if tier in ("F", "G", "H"):
        lean_ok = [r for r in ok if r["lean_kernel"]]
        sk = [r["second_kernel"] for r in lean_ok if r.get("second_kernel")]
        t["second_kernel_accepts"] = prop(sum(s["verdict"] == "accepted" for s in sk), len(lean_ok))
        t["second_kernel_median_s"] = round(statistics.median(s["seconds"] for s in sk), 2)
        t["second_kernel_max_s"] = round(max(s["seconds"] for s in sk), 1)
        t["second_kernel_points"] = [[s["declarations"], s["seconds"]] for s in sk if s["verdict"] == "accepted"]
        t["replay_identical"] = prop(sum(r["S0"]["same"] for r in ok), len(ok))
    if tier == "F":
        k1 = [r for r in ok if r.get("K1") in ("rejected", "accepted")]
        t["K1_rejected"] = prop(sum(r["K1"] == "rejected" for r in k1), len(k1))
        t["K1_na"] = sum(r.get("K1") == "n/a" for r in ok)
        t["K1_accepted"] = [r["name"] for r in k1 if r["K1"] == "accepted"]
        k2 = [r for r in ok if "K2" in r and "error" not in r["K2"]]
        t["K2_withheld"] = prop(sum(not r["K2"]["converged"] and not r["K2"]["kernel_verified"] for r in k2), len(k2))
        t["K2_second_kernel_rejects"] = prop(sum(r["K2"]["second_kernel_direct"] == "rejected" for r in k2), len(k2))
        muts = [m for r in ok for m in r["mutations"]]
        t["unsound_offline_passes"] = prop(sum(m["unsound_pass"] for m in muts), len(muts))
        t["offline_ops"] = {op: prop(sum(m["offline_hit"] for m in muts if m["op"] == op), sum(m["op"] == op for m in muts)) for op in OPS}
        t["offline_ge_live_every_item"] = all(m["offline_hit"] or not m["live_hit"] for m in muts)
        t["replay_median_ms"] = round(1000 * statistics.median(r["S0"]["time"] for r in ok), 1)
        t["snapshot_kib_median"] = round(statistics.median(r["snapshot_bytes"] for r in ok) / 1024, 1)
    c2 = [r for r in ok if "c2" in r]
    if tier == "E":
        c2 = [r for r in ok if "c2e" in r]
        t["c2_honest_rejected"] = prop(sum(bool(r["c2e"]["H_errors"]) for r in c2), len(c2))
        t["c2_errors_caught"] = prop(sum(r["c2e"]["N_detected"] for r in c2), len(c2))
        t["c2_items"] = [[r["name"], r["c2e"]["N_kind"], r["c2e"]["N_detected"], r["c2e"]["H_errors"]] for r in c2]
    elif c2 and tier == "A":  # Tier A C2: Claude-written honest narrations only (P-A5)
        t["c2_honest_rejected"] = prop(sum(bool(r["c2"]["it0_errors"]) for r in c2), len(c2))
    elif c2:
        t["c2_honest_rejected"] = prop(sum(bool(r["c2"]["H_errors"]) for r in c2), len(c2))
        t["c2_errors_caught"] = prop(sum(r["c2"]["N_detected"] for r in c2), len(c2))
        t["c2_items"] = [[r["name"], r["c2"]["N_kind"], r["c2"]["N_detected"], r["c2"]["H_errors"]] for r in c2]
    out["tiers"][tier] = t

# Pooled over the last four Mathlib tiers (E–H): C1 false rejects and theorems
last4 = [out["tiers"][x] for x in "EFGH"]
out["pooled_EH"] = {"n": sum(t["n"] for t in last4), "false_reject": prop(sum(t["false_reject"]["k"] for t in last4), sum(t["n"] for t in last4))}
skt = [out["tiers"][x] for x in "FGH"]
pts = [p for t in skt for p in t["second_kernel_points"]]
secs = sorted(p[1] for p in pts)
out["pooled_FH_second_kernel_time"] = {"n": len(pts), "median_s": round(statistics.median(secs), 2), "max_s": round(max(secs), 1),
                                       "max_declarations": max(p[0] for p in pts), "min_declarations": min(p[0] for p in pts),
                                       "share_over_30s": prop(sum(s > 30 for s in secs), len(secs))}
out["pooled_FH_second_kernel"] = prop(sum(t["second_kernel_accepts"]["k"] for t in skt), sum(t["second_kernel_accepts"]["n"] for t in skt))
out["pooled_FH_replay"] = prop(sum(t["replay_identical"]["k"] for t in skt), sum(t["replay_identical"]["n"] for t in skt))
# C2 pooled over the tiers with both honest and planted-error narrations (E, G, H)
c2t = [out["tiers"][x] for x in "EGH"]
out["pooled_EGH_c2"] = {"honest_rejected": prop(sum(t["c2_honest_rejected"]["k"] for t in c2t), sum(t["c2_honest_rejected"]["n"] for t in c2t)),
                        "errors_caught": prop(sum(t["c2_errors_caught"]["k"] for t in c2t), sum(t["c2_errors_caught"]["n"] for t in c2t))}
targ = [i for x in "GH" for i in out["tiers"][x]["c2_items"] if not i[1].startswith("other")]
out["GH_targeted_kinds_caught"] = prop(sum(i[2] for i in targ), len(targ))
# Words-only planted errors ("other" kinds) in G and H
other = [i for x in "GH" for i in out["tiers"][x]["c2_items"] if i[1].startswith("other")]
out["words_only_caught"] = prop(sum(i[2] for i in other), len(other))
# Baseline v0.4.9 on Tier E's C2 HELD items, and v0.4.9 on Tier E DEV for M9–M11
b = json.load(open(os.path.join(ST, "tier_e/baseline_c2e_held_v9.json")))
out["E_baseline_v049_errors_caught"] = prop(sum(x["N_detected"] for x in b), len(b))
dv = json.load(open(os.path.join(ST, "tier_e/dev_E_v9.json")))
out["E_dev_v049_semantic_ops"] = {op: prop(sum(m["hit"] for r in dv if "mutations" in r for m in r["mutations"] if m["op"] == op and m["base"] == "C1"),
                                           sum(1 for r in dv if "mutations" in r for m in r["mutations"] if m["op"] == op and m["base"] == "C1")) for op in ("M9", "M10", "M11")}
# Corpus funnels
fun = {}
for tier, d in (("A", "tier_a_core"), ("B", "tier_b"), ("C", "tier_c"), ("D", "tier_d"), ("E", "tier_e"), ("F", "tier_f"), ("G", "tier_g"), ("H", "tier_h")):
    f = json.load(open(os.path.join(ST, d, "funnel.json")))
    okc = sum(v for k, v in f.items() if k.endswith(":ok")); fail = sum(v for k, v in f.items() if k.endswith(":fail"))
    surv = json.load(open(os.path.join(ST, d, "survivors.json")))
    fun[tier] = {"tried": okc + fail, "compiled": okc, "files": len({s["path"] for s in surv}),
                 "dev": sum(s.get("split") == "DEV" for s in surv), "held": sum(s.get("split") == "HELD" for s in surv)}
out["funnels"] = fun
out["totals"] = {"held_rows": sum(t["n_rows"] for t in out["tiers"].values()),
                 "held_analysable": sum(t["n"] for t in out["tiers"].values()),
                 "mutants": sum(v["n"] for t in out["tiers"].values() for o, v in t["ops"].items() if o != "M1_err_or_warn"),
                 "mathlib_held_rows": sum(t["n_rows"] for k, t in out["tiers"].items() if k != "A")}
# Tier Q: the deployment model (qwen2.5-coder 7B, Q4_K_M) through the loop; machine-decided measures only
qd = os.path.join(ST, "tier_q")
if os.path.exists(os.path.join(qd, "held_Q.json")):
    import re
    qrows = json.load(open(os.path.join(qd, "held_Q.json")))
    qok = [r for r in qrows if "converged" in r]
    qcalls = [json.loads(line) for line in open(os.path.join(qd, "shim_requests.jsonl"))]
    disc = {round(float(x), 4) for x in re.findall(r"\b(1\d{9}\.\d{4})\b", open(os.path.join(qd, "INTERRUPTIONS.md")).read())}
    kept = [c for c in qcalls if round(c["t"], 4) not in disc]
    usable = [r for r in qok if not r["first_unusable"]]
    own = [r for r in qok if r["converged"] and not r["used_fallback"] and not r["first_unusable"]]
    first_ok = [r for r in usable if r["first_passed"]]
    repaired = [r for r in own if not r["first_passed"]]
    fb = [r for r in qok if r["converged"] and (r["used_fallback"] or r["first_unusable"])]
    codes = {}
    for r in usable:
        for sev, c, _, _ in r["first_findings"]:
            if sev == "ERROR":
                codes[c] = codes.get(c, 0) + 1
    th_codes = {}
    for r in usable:
        for c in {c for sev, c, _, _ in r["first_findings"] if sev == "ERROR"}:
            th_codes[c] = th_codes.get(c, 0) + 1
    pt = [c["prompt_tokens"] for c in kept if "error" not in c]
    aud = [a for r in qrows for a in r.get("audit", [])]
    out["tier_q"] = {
        "n_rows": len(qrows), "n": len(qok),
        "engine_crashes": prop(sum("engine_crash" in r for r in qrows), len(qrows)),
        "parse_errors": sum("parse_error" in r for r in qrows),
        "first_usable": prop(len(usable), len(qok)),
        "first_passed": prop(len(first_ok), len(usable)),
        "own_certified": prop(len(own), len(qok)),
        "own_after_repair": len(repaired),
        "fallback_certified": prop(len(fb), len(qok)),
        "not_converged": sum(not r["converged"] for r in qok),
        "kernel_verified": prop(sum(r["kernel_verified"] for r in qok), len(qok)),
        "calls_per_theorem": {str(k): sum(r["llm_calls"] == k for r in qok) for k in sorted({r["llm_calls"] for r in qok})},
        "first_error_codes": dict(sorted(codes.items(), key=lambda x: -x[1])),
        "first_error_codes_theorems": dict(sorted(th_codes.items(), key=lambda x: -x[1])),
        "calls_kept": len(kept), "calls_discarded": len(qcalls) - len(kept), "interrupted": len(disc) and
            len(re.findall(r"^\| \d+ \|", open(os.path.join(qd, "INTERRUPTIONS.md")).read(), re.M)),
        "prompt_tokens_median": statistics.median(pt), "prompt_tokens_max": max(pt), "prompt_overflow": sum(p >= 4096 for p in pt),
        "call_s_median": round(statistics.median(c["seconds"] for c in kept if "error" not in c), 1),
        "theorem_s_median": round(statistics.median(r["time"] for r in qok)),
        "hours_total": round(sum(r["time"] for r in qok) / 3600, 1),
        "audit_items": len(aud),
        "audit_first": sum("first" in a["conditions"] for a in aud),
        "audit_certified": sum("certified" in a["conditions"] for a in aud),
        "audit_first_flagged": sum("first" in a["conditions"] and bool(a["verifier_errors_first"]) for a in aud),
    }
    need_repair = [r for r in usable if not r["first_passed"]]
    mrep = msame = 0
    for r in qok:
        model = r["trace"][:r["llm_calls"]]
        for x, y in zip(model, model[1:]):
            mrep += 1
            msame += sorted(x) == sorted(y)
    out["tier_q"].update({
        "repair_success": prop(len(repaired), len(need_repair)),
        "model_repair_answers": mrep, "model_repair_unchanged": msame,
        "own_by_length": {k: [sum(1 for r in qok if r.get("length") == k and r in own), sum(1 for r in qok if r.get("length") == k)]
                          for k in ("1", "2-3", "4-7", "8+")},
        "own_by_family": {k: [sum(1 for r in qok if r.get("family") == k and r in own), sum(1 for r in qok if r.get("family") == k)]
                          for k in sorted({r.get("family") for r in qok})},
        "rejected_only_tactic_field": sum({c for sev, c, _, _ in r["first_findings"] if sev == "ERROR"} == {"TACTIC_MISMATCH"}
                                          for r in need_repair),
        "first_warn_unverified": sum(c == "UNVERIFIED_CLAIM" for r in usable for sev, c, _, _ in r["first_findings"] if sev == "WARN"),
        "completion_tokens_median": statistics.median(c["completion_tokens"] for c in kept if "error" not in c),
        "call_s_max": round(max(c["seconds"] for c in kept if "error" not in c)),
        "theorem_s_max": round(max(r["time"] for r in qok)),
    })
json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)

# Console summary
for tier, t in out["tiers"].items():
    ops = " ".join(f"{op}:{v['pct']}" for op, v in t["ops"].items())
    print(f"{tier} v{t['toolkit']} n={t['n']} FR={t['false_reject']['k']}/{t['n']} conv={t['converged']['pct']} kern={t['kernel']['pct']} med={t['median_s']}s | {ops}")
print("pooled E–H:", out["pooled_EH"]); print("second kernel F–H:", out["pooled_FH_second_kernel"], "replay:", out["pooled_FH_replay"])
print("words-only:", out["words_only_caught"], "| E baseline v0.4.9:", out["E_baseline_v049_errors_caught"], "| E DEV v0.4.9:", out["E_dev_v049_semantic_ops"])
print("funnels:", out["funnels"])
for x in "EGH": print(x, "C2 honest rejected", out["tiers"][x]["c2_honest_rejected"], "| errors caught", out["tiers"][x]["c2_errors_caught"])
F = out["tiers"]["F"]; print("F:", F["K1_rejected"], F["K1_na"], F["K1_accepted"], F["K2_withheld"], F["unsound_offline_passes"], F["replay_median_ms"], F["second_kernel_median_s"])
