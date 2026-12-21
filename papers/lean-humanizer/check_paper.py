"""Check every reported number in the paper (and the docs' headline numbers) against results.json.

Run compute_results.py first. Exit 1 on any mismatch. Each check builds the expected text from the computed
results and requires it to occur in the document; numbers are never copied into this file by hand, except the
prediction tallies, which are parsed from stress_test/INDEX.md.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
R = json.load(open(os.path.join(HERE, "results.json")))
T = R["tiers"]
paper = open(os.path.join(HERE, "lean-humanizer-paper.md"), encoding="utf-8").read()
docs = {f: open(os.path.join(REPO, "lean-humanizer", "docs", f), encoding="utf-8").read()
        for f in ("ORACLE.md", "ARCHITECTURE.md", "VERIFICATION_CODES.md", "USER_GUIDE.md", "README.md")}
fails, n_checks = [], 0


def num(x):
    """Render like the paper: drop a trailing .0 only for 0 and 100."""
    return {0.0: ["0", "0.0"], 100.0: ["100", "100.0"]}.get(float(x), [f"{x}"])


def ci(c):
    return [f"[{a}, {b}]" for a in num(c[0]) for b in num(c[1])]


def need(text, options, where="paper", label=""):
    global n_checks
    n_checks += 1
    options = [options] if isinstance(options, str) else options
    if not any(o in text for o in options):
        fails.append(f"{where}: {label or options[0]!r} not found (expected one of {options[:4]})")


def thousands(n):
    return f"{n:,}"


# Totals and abstract
tot = R["totals"]
need(paper, thousands(tot["held_rows"]) + " theorems", label="held total")
need(paper, thousands(tot["held_analysable"]) + " analysable", label="analysable")
need(paper, thousands(tot["mutants"]) + " mutated explanations", label="mutants")
need(paper, thousands(tot["mathlib_held_rows"]) + " from Mathlib", label="Mathlib held")
pe = R["pooled_EH"]["false_reject"]
need(paper, f"0/{pe['n']}; Wilson 95 % interval 0–{pe['ci'][1]} %", label="abstract pooled FR")
need(paper, [f"0 of {pe['n']} honest explanations were rejected {c}" for c in ci(pe["ci"])], label="§5.1 pooled FR")
sk = R["pooled_FH_second_kernel"]
need(paper, f"{sk['k']} of {sk['n']} proofs", label="abstract SK")
need(paper, [f"{sk['k']}/{sk['n']} {c}" for c in ci(sk["ci"])], label="§5.4 SK")
up = T["F"]["unsound_offline_passes"]
need(paper, f"0 of {thousands(up['n'])}", label="abstract replay")
need(paper, [f"0/{thousands(up['n'])} {c}" for c in ci(up["ci"])], label="§5.4 replay")
rp = R["pooled_FH_replay"]
need(paper, f"live verdict on {rp['k']}/{rp['n']} theorems", label="replay identical")
c2 = R["pooled_EGH_c2"]
need(paper, f"{c2['errors_caught']['k']} of {c2['errors_caught']['n']} cases", label="abstract C2")
gt = R["GH_targeted_kinds_caught"]
need(paper, f"{gt['k']} of {gt['n']} of the kinds", label="abstract targeted")
need(paper, [f"{gt['k']} of the {gt['n']} errors of a targeted kind {c}" for c in ci(gt["ci"])], label="§5.3 targeted")
wo = R["words_only_caught"]
need(paper, f"None of the {wo['n']} planted errors stated only in words", label="abstract words-only")
need(paper, [f"0 of {wo['n']} were caught {c}" for c in ci(wo["ci"])], label="§5.3 words-only")
m1s = [T[t]["ops"]["M1"]["pct"] for t in "AB"]
need(paper, f"from {min(m1s):.0f}–{max(m1s):.0f} % to {T['H']['ops']['M1']['pct']:.0f} %", label="abstract M1 rise")

# Table 2: funnels
for t, f in R["funnels"].items():
    dev = f["dev"] if f["dev"] else "—"
    row = f"| {t} | {'Lean core' if t == 'A' else 'Mathlib'} | {T[t]['toolkit']} | {f['tried']} | {f['compiled']} | {f['files']} | {dev} | {f['held']} |"
    need(paper, row, label=f"Table 2 row {t}")
rates = [100 * f["compiled"] / f["tried"] for f in R["funnels"].values()]
need(paper, f"({round(min(rates))}–{round(max(rates))} % of those tried)", label="compile rate range")

# Table 3: false rejection
for t, v in T.items():
    fr = v["false_reject"]
    frs = f"{fr['k']} ({fr['pct']} %) {ci(fr['ci'])[0]}" if fr["k"] else [f"0 {c}" for c in ci(fr["ci"])]
    conv = v["converged"]["pct"]
    convs = "100 %" if conv == 100 else f"{conv} %"
    kern = f"{v['kernel']['k']}/{v['kernel']['n']}"
    for fs in ([frs] if isinstance(frs, str) else frs):
        if f"| {t} | {v['toolkit']} | {v['n']} | {fs} | {convs} | {kern} |" in paper:
            break
    else:
        fails.append(f"paper: Table 3 row {t} mismatch")
    n_checks += 1

# M2–M8 floor and denominators
cells = [(t, o, v["ops"][o]) for t, v in T.items() for o in ("M2", "M3", "M4", "M5", "M6", "M7", "M8")]
low = min(cells, key=lambda c: c[2]["pct"])
need(paper, f"at least {low[2]['pct']} % in every tier", label="M2–M8 floor")
need(paper, f"denominators from {min(c[2]['n'] for c in cells)} to {max(c[2]['n'] for c in cells)}", label="M2–M8 n range")
need(paper, f"{low[1]} in Tier {low[0]}, {low[2]['k']}/{low[2]['n']}", label="lowest cell")

# Table 4: semantic operators
for o in ("M9", "M10", "M11"):
    cells4 = []
    for t in "EFGH":
        x = T[t]["ops"][o]
        cells4.append(f"{x['k']}/{x['n']} ({'100' if x['pct'] == 100 else x['pct']} %)")
    need(paper, " | ".join(cells4), label=f"Table 4 {o}")
dv = R["E_dev_v049_semantic_ops"]
need(paper, ", ".join(f"{o} {dv[o]['k']}/{dv[o]['n']}" for o in ("M9", "M10", "M11")), label="v0.4.9 semantic baseline")

# Table 5: M1
need(paper, " | ".join(f"{T[t]['ops']['M1']['pct']} %" for t in "ABCDEFGH"), label="Table 5 error row")
ew = [f"{T[t]['ops']['M1_err_or_warn']['pct']} %" if "M1_err_or_warn" in T[t]["ops"] else "—" for t in "ABCDEFGH"]
need(paper, " | ".join(ew), label="Table 5 error-or-warning row")
m1n = [T[t]["ops"]["M1"]["n"] for t in "ABCDEFGH"]
need(paper, f"n = {min(m1n)}–{max(m1n)} per tier", label="Table 5 n")
d_on = [T[t]["ops"]["M1"]["pct"] for t in "DEFGH"]
need(paper, f"M1 detection held at {min(d_on):.1f}–{max(d_on):.1f} %", label="M1 D onward")
fl, fo = T["F"]["ops"]["M1"], T["F"]["offline_ops"]["M1"]
need(paper, f"({fl['k']}/{fl['n']}) was measured live", label="F live M1")
need(paper, f"caught {fo['k']}/{fo['n']}", label="F offline M1")
stricter = sum(T["F"]["offline_ops"][o]["k"] - T["F"]["ops"][o]["k"] for o in T["F"]["ops"])
need(paper, f"stricter than live on {['zero','one','two','three','four','five','six','seven'][stricter]} items", label="replay stricter")
need(docs["ORACLE.md"], f"M1 {fo['k']} vs {fl['k']} caught, M11 {T['F']['offline_ops']['M11']['k']} vs {T['F']['ops']['M11']['k']}",
     "ORACLE.md", "replay stricter detail")

# Table 6: C2
for t in "EGH":
    h, e = T[t]["c2_honest_rejected"], T[t]["c2_errors_caught"]
    need(paper, f"| {t} ({T[t]['toolkit']}) | {h['k']}/{h['n']} | {e['k']}/{e['n']}", label=f"Table 6 {t}")
need(paper, f"{c2['honest_rejected']['k']}/{c2['honest_rejected']['n']} ({c2['honest_rejected']['pct']} %) {ci(c2['honest_rejected']['ci'])[0]}",
     label="Table 6 pooled honest")
need(paper, f"{c2['errors_caught']['k']}/{c2['errors_caught']['n']} ({c2['errors_caught']['pct']} %) {ci(c2['errors_caught']['ci'])[0]}",
     label="Table 6 pooled caught")
b = R["E_baseline_v049_errors_caught"]
need(paper, f"v0.4.9 on the same items: {b['k']}/{b['n']}", label="E baseline")
ah = T["A"]["c2_honest_rejected"]
need(paper, f"{ah['k']} of {ah['n']} honest narrations were rejected", label="A C2")

# Oracles
k1, k2 = T["F"]["K1_rejected"], T["F"]["K2_withheld"]
need(paper, f"rejected {k1['k']} times in {k1['n']}; {T['F']['K1_na']} theorems had no suitable donor", label="K1")
need(paper, f"rejected {k1['k']}/{k1['k']}", label="K1 invalid swaps")
need(paper, f"withheld {k2['k']}/{k2['n']}", label="K2")
need(paper, f"alone rejected all {T['F']['K2_second_kernel_rejects']['k']}", label="K2 nanoda")
need(paper, f"{T['F']['K1_accepted'][0]}", label="K1 accepted name")
need(paper, f"{T['F']['replay_median_ms']} ms at the median, and snapshots were {T['F']['snapshot_kib_median']} KiB", label="replay cost")

# Cost
need(paper, f"| A | {T['A']['median_s']} s | {T['A']['p95_s']:.2f} s |", label="Table 7 A")
bm = [T[t]["median_s"] for t in "BCDE"]; bp = [T[t]["p95_s"] for t in "BCDE"]
need(paper, f"| B–E | {min(bm):.2f}–{max(bm):.2f} s | {min(bp):.2f}–{max(bp):.2f} s |", label="Table 7 B–E")
fm = [T[t]["median_s"] for t in "FGH"]; fp = [T[t]["p95_s"] for t in "FGH"]
need(paper, f"| F–H | {min(fm):.2f}–{max(fm):.2f} s | {min(fp):.1f}–{max(fp):.1f} s |", label="Table 7 F–H")
st = R["pooled_FH_second_kernel_time"]
need(paper, f"its median was {st['median_s']} s", label="SK median")
need(paper, f"{st['share_over_30s']['k']} of {st['n']} runs ({st['share_over_30s']['pct']} %) took over 30 s", label="SK tail")
need(paper, f"the maximum was {st['max_s']} s", label="SK max")
need(paper, f"from {st['min_declarations']} to {thousands(st['max_declarations'])} declarations", label="SK closure range")
need(docs["ORACLE.md"], f"median second-kernel time was {round(st['median_s'], 1)} s and the maximum {st['max_s']} s", "ORACLE.md", "SK time")
need(docs["ORACLE.md"], f"{T['F']['snapshot_kib_median']} KiB", "ORACLE.md", "snapshot size")
need(docs["ORACLE.md"], f"{T['F']['replay_median_ms']} ms", "ORACLE.md", "replay time")
need(docs["ORACLE.md"], f"{sk['k']}/{sk['n']}", "ORACLE.md", "replay identical")
need(docs["ARCHITECTURE.md"], f"about {min(bm):.1f}–{max(bm):.1f} s without the second kernel", "ARCHITECTURE.md", "C1 time B–E")
need(docs["ARCHITECTURE.md"], f"about {min(fm):.1f}–{max(fm):.1f} s with it", "ARCHITECTURE.md", "C1 time F–H")
need(docs["README.md"], f"0 of {wo['n']} such errors were caught", "docs/README.md", "words-only")
need(docs["VERIFICATION_CODES.md"], f"{wo['n']}", "VERIFICATION_CODES.md", "words-only")
for o, lab in (("M2", "M2"), ("M3", "M3"), ("M4", "M4"), ("M8", "M8"), ("M9", "M9"), ("M10", "M10"), ("M11", "M11")):
    x = T["H"]["ops"][o]
    need(docs["VERIFICATION_CODES.md"], f"({lab}): {x['k']}/{x['n']}", "VERIFICATION_CODES.md", f"Tier H {o}")
x = T["H"]["ops"]["M1"]
need(docs["VERIFICATION_CODES.md"], f"{x['k']}/{x['n']} as errors", "VERIFICATION_CODES.md", "Tier H M1")

# Predictions, parsed from INDEX.md (tiers A–H)
idx = open(os.path.join(REPO, "lean-humanizer", "stress_test", "INDEX.md"), encoding="utf-8").read()
held = fals = notrun = 0
for line in idx.splitlines():
    m = re.match(r"\| ([A-H]) \|", line)
    if not m:
        continue
    cell = line.rstrip(" |").split("|")[-1]
    held += sum(int(a) for a in re.findall(r"(\d+) ✔", cell))
    fals += sum(int(a) for a in re.findall(r"(\d+) ✘", cell))
    notrun += sum(int(a) for a in re.findall(r"(\d+) not run", cell))
total = held + fals + notrun
need(paper, f"Of the {total} predictions for Tiers A–H, {held} held, {fals} were falsified, and {notrun} were not run", label="abstract predictions")
need(paper, f"made {total} directional predictions. {held} held, {fals} were falsified, and {notrun} were not run",
     label="§5.6 predictions")
need(paper, f"| A: kernel accepts 100 % | {T['A']['kernel']['k']}/{T['A']['kernel']['n']} |", label="Table 8 A kernel")
need(paper, f"{T['B']['ops']['M1_err_or_warn']['pct']} % {ci(T['B']['ops']['M1_err_or_warn']['ci'])[0]}", label="Table 8 B")
need(paper, f"{T['C']['ops']['M1_err_or_warn']['pct']} % {ci(T['C']['ops']['M1_err_or_warn']['ci'])[0]}", label="Table 8 C")
need(paper, f"| {k1['k']}/{k1['n']} |", label="Table 8 F")
need(paper, f"| {T['H']['c2_honest_rejected']['k']}/{T['H']['c2_honest_rejected']['n']} |", label="Table 8 H")
need(paper, f"| {T['E']['c2_honest_rejected']['k']}/{T['E']['c2_honest_rejected']['n']} |", label="Table 8 E")

# Defects listed in INDEX.md (0.4.5–0.5.4); '<;>' contains a ';' and is not a separator
blk = idx.split("Defects found and fixed by the loop:")[1].split("\n\n")[0]
ndef = sum(len([x for x in ln.split(":", 1)[1].replace("<;>", "<SEMI>").split(";") if x.strip()])
           for ln in blk.strip().splitlines())
need(paper, f"found and fixed {ndef} defects", label="defect count")

# Tier Q (deployment model)
Q = R["tier_q"]
own, fp, rs, cr = Q["own_certified"], Q["first_passed"], Q["repair_success"], Q["engine_crashes"]
need(paper, f"certified on only {own['k']} of {own['n']} theorems", label="abstract Q own")
need(paper, f"its repairs fixed {rs['k']} of {rs['n']} flagged answers", label="abstract Q repair")
need(paper, f"on {Q['n']} fresh theorems", label="abstract Q n")
need(paper, [f"| First answer usable (valid JSON, right steps) | {Q['first_usable']['k']} {c} |" for c in ci(Q["first_usable"]["ci"])], label="Table 9 usable")
need(paper, f"| First answer certified as written | {fp['k']} ({fp['pct']} %) {ci(fp['ci'])[0]} |", label="Table 9 first")
need(paper, f"| Certified after a model repair | {Q['own_after_repair']} |", label="Table 9 repaired")
need(paper, f"| Model repairs failed; deterministic narrator certified | {Q['fallback_certified']['k']} |", label="Table 9 fallback")
need(paper, f"| Not converged; engine crash | {Q['not_converged']}; {cr['k']} |", label="Table 9 nc/crash")
need(paper, f"All {Q['kernel_verified']['k']} final explanations were kernel-verified", label="Q kernel")
need(paper, [f"no crash, {cr['k']}/{cr['n']} {c}" for c in ci(cr["ci"])], label="P-Q1")
need(paper, f"certified on {own['k']}/{own['n']} theorems ({own['pct']} % {ci(own['ci'])[0]})", label="P-Q2")
bl, bf = Q["own_by_length"], Q["own_by_family"]
need(paper, f"It survived on {bl['1'][0]}/{bl['1'][1]} one-step proofs and {bl['2-3'][0]}/{bl['2-3'][1]} two- to three-step proofs, "
            f"but on {bl['4-7'][0]}/{bl['4-7'][1]} four- to seven-step proofs and {bf['rewriting'][0]}/{bf['rewriting'][1]} rewriting proofs", label="Q shape")
tc = Q["first_error_codes_theorems"]
need(paper, f"in the `tactic` field ({tc['TACTIC_MISMATCH']} theorems; the only error in {Q['rejected_only_tactic_field']})", label="Q tactic field")
need(paper, f"binders not named ({tc['UNMENTIONED_BINDER']})", label="Q binder")
need(paper, f"named results the step does not use ({tc['UNGROUNDED_CITATION']})", label="Q citation")
need(paper, f"\"trivially true\" ({tc['UNGROUNDED_RHETORIC']})", label="Q rhetoric")
need(paper, f"cited lemmas foreign to the proof ({tc['HALLUCINATED_SYMBOL']})", label="Q symbols")
need(paper, ["Twelve first answers drew undecided-formula warnings"] if Q["first_warn_unverified"] == 12 else [f"{Q['first_warn_unverified']} first answers"], label="Q warnings")
need(paper, f"the model fixed one: {rs['k']}/{rs['n']} ({rs['pct']} % {ci(rs['ci'])[0]})", label="Q repair rate")
need(paper, f"In {Q['model_repair_unchanged']} of its {Q['model_repair_answers']} repair answers", label="Q repair unchanged")
need(paper, f"{Q['model_repair_unchanged']} of its {Q['model_repair_answers']} repair answers repeated", label="Q discussion")
need(paper, f"median of {Q['prompt_tokens_median']} tokens and a maximum of {thousands(Q['prompt_tokens_max'])}", label="Q prompt")
need(paper, f"took {round(Q['call_s_median'])} s at the median on the CPU, and a theorem took {Q['theorem_s_median']} s", label="Q time")
need(paper, f"Tier Q's {Q['audit_items']} blind rating items", label="Q audit items threats")
need(paper, f"Tier Q's {Q['audit_items']} shuffled steps", label="Q audit items limits")
need(paper, f"but the model's own text only on {own['k']} of {own['n']} theorems", label="Q conclusion")
need(paper, f"Two chunks were cut short", label="Q interruptions") if Q["interrupted"] == 2 else fails.append("interruptions changed")

# Tier Q numbers repeated in the docs and the tier report
LH = os.path.join(REPO, "lean-humanizer")
ig = open(os.path.join(LH, "docs", "INTEGRATION_GUIDE.md"), encoding="utf-8").read()
ev = open(os.path.join(LH, "docs", "EVALUATION.md"), encoding="utf-8").read()
rq = open(os.path.join(LH, "stress_test", "tier_q", "REPORT_TIER_Q.md"), encoding="utf-8").read()
top = open(os.path.join(REPO, "README.md"), encoding="utf-8").read()
need(ig, f"it passed the verifier as written {fp['k']} times", "INTEGRATION_GUIDE.md", "Q first")
need(ig, f"repaired a flagged answer once in {rs['n']} tries", "INTEGRATION_GUIDE.md", "Q repair")
need(ig, f"in {Q['model_repair_unchanged']} of {Q['model_repair_answers']} cases", "INTEGRATION_GUIDE.md", "Q unchanged")
need(ev, f"Tier Q's {Q['audit_items']} rating items", "EVALUATION.md", "Q audit")
need(ev, f"falsified, {own['k']}/{own['n']}", "EVALUATION.md", "P-Q2")
need(top, f"certified on {own['k']}/{own['n']}", "README.md", "Q own")
need(top, f"fixed {rs['k']} of {rs['n']}", "README.md", "Q repair")
need(rq, f"{own['k']}/{own['n']} = {own['pct']} % {ci(own['ci'])[0]}", "REPORT_TIER_Q.md", "P-Q2")
need(rq, f"{rs['k']}/{rs['n']} = {rs['pct']} % {ci(rs['ci'])[0]}", "REPORT_TIER_Q.md", "repair")
need(rq, f"accepted {fp['k']}/{Q['n']} as written ({fp['pct']} % {ci(fp['ci'])[0]})", "REPORT_TIER_Q.md", "first passed")
need(rq, f"{Q['audit_items']} items", "REPORT_TIER_Q.md", "audit items")
need(rq, f"median {Q['prompt_tokens_median']} tokens, max {thousands(Q['prompt_tokens_max'])}", "REPORT_TIER_Q.md", "prompt")
need(rq, f"median {Q['theorem_s_median']} s, max {thousands(Q['theorem_s_max'])} s; total {Q['hours_total']} h", "REPORT_TIER_Q.md", "time")
need(rq, f"| Model calls | {Q['calls_kept']}:", "REPORT_TIER_Q.md", "calls")
need(rq, f"{Q['first_warn_unverified']} first answers" if Q["first_warn_unverified"] != 12 else "Twelve first answers", "REPORT_TIER_Q.md", "warnings")

print(f"{n_checks} checks, {len(fails)} failures")
for f in fails:
    print("  FAIL", f)
sys.exit(1 if fails else 0)
