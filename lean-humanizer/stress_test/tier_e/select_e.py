import hashlib, json, random, sys, os
sys.path.insert(0, "/home/claude/tierD/toolkit_v9/src")
from lean_humanizer import Lean4ProofParser, Lean4SubprocessChecker, ProofAlignmentVerifier, LocalLLMHumanizerBackend
seed = int(hashlib.sha256(open("PREREG_E.md", "rb").read()).hexdigest()[:8], 16)
surv = json.load(open("survivors.json")); rng = random.Random(seed + 3)
fams = ["rewriting", "structural", "goalbuild", "decision", "other"]
pick = {"DEV": [], "HELD": []}; need = {"DEV": 6, "HELD": 12}
for sp in ("DEV", "HELD"):
    pools = {f: [s for s in surv if s["split"] == sp and s["family"] == f] for f in fams}
    for f in fams: rng.shuffle(pools[f])
    i = 0
    while len(pick[sp]) < need[sp] and any(pools.values()):
        f = fams[i % len(fams)]; i += 1
        while pools[f]:
            s = pools[f].pop()
            try: n = len(Lean4ProofParser().parse(open(s["file"]).read()).steps)
            except Exception: continue
            if 1 <= n <= 5: pick[sp].append(s); break
json.dump(pick, open("c2e_selection.json", "w"), indent=1)
ck = Lean4SubprocessChecker(lean_bin="/tmp/lean-4.36.0-linux/bin/lean", project_dir="/home/claude/mathlib/mathlib4", timeout_sec=900)
v = ProofAlignmentVerifier(compiler=ck); be = LocalLLMHumanizerBackend()
for sp in ("DEV", "HELD"):
    for s in pick[sp]:
        spec = Lean4ProofParser().parse(open(s["file"]).read()); v.prepare(spec)
        p = json.loads(be._build_prompt(spec))
        print(f"#### {sp} {s['file'].split('/')[-1][:-5]} [{s['family']}] {p['theorem']} ⊢ {p['conclusion'][:150]}")
        for st in p["steps"]:
            gb = " || ".join(g.replace("\n", " ¦ ") for g in (st.get("goals_before") or ["?"]))[:260]
            ga = st.get("goals_after"); ga = "None" if ga is None else (" || ".join(g.replace("\n", " ¦ ") for g in ga)[:220] or "[]")
            print(f"  {st['step_id']} {st['tactic']} :: {st['raw'][:140]} | in={st['introduced_symbols']}\n     BEFORE: {gb}\n     AFTER: {ga}")
