"""C2 sub-sample: 24 theorems (8 DEV, 16 HELD) with 1-6 parsed steps, seeded round-robin over families."""
import hashlib, json, random, sys
sys.path.insert(0, "toolkit_v4/src")
from lean_humanizer import Lean4ProofParser, Lean4SubprocessChecker, ProofAlignmentVerifier, LocalLLMHumanizerBackend
seed = int(hashlib.sha256(open("PREREG_A.md", "rb").read()).hexdigest()[:8], 16)
surv = json.load(open("survivors.json"))
rng = random.Random(seed + 2)
fams = ["rewriting", "structural", "goalbuild", "decision", "other"]
pick = {"DEV": [], "HELD": []}; need = {"DEV": 8, "HELD": 16}
for sp in ("DEV", "HELD"):
    pools = {f: [s for s in surv if s["split"] == sp and s["family"] == f] for f in fams}
    for f in fams: rng.shuffle(pools[f])
    i = 0
    while len(pick[sp]) < need[sp] and any(pools.values()):
        f = fams[i % len(fams)]; i += 1
        while pools[f]:
            s = pools[f].pop()
            try:
                n = len(Lean4ProofParser().parse(open(s["file"]).read()).steps)
            except Exception:
                continue
            if 1 <= n <= 6:
                pick[sp].append(s); break
json.dump(pick, open("c2_selection.json", "w"), indent=1)
v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin="/tmp/lean-4.36.0-linux/bin/lean", timeout_sec=300))
be = LocalLLMHumanizerBackend()
for sp in ("DEV", "HELD"):
    for s in pick[sp]:
        src = open(s["file"]).read(); spec = Lean4ProofParser().parse(src); v.prepare(spec)
        p = json.loads(be._build_prompt(spec))
        print(f"#### {sp} {s['file']} [{s['family']}] {p['theorem']} hyps={p['hypotheses']} ⊢ {p['conclusion']}")
        for st in p["steps"]:
            gb = (st.get("goals_before") or ["?"])[0].replace("\n", " ¦ ")[:230]
            ga = st.get("goals_after"); ga = "None" if ga is None else (" || ".join(g.replace("\n", " ¦ ") for g in ga)[:200] or "[]")
            print(f"  {st['step_id']} {st['tactic']} :: {st['raw'][:150]} | in={st['introduced_symbols']} br={st['branch_label']}\n     BEFORE: {gb}\n     AFTER: {ga}")
