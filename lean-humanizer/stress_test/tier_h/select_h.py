import hashlib, json, random, sys
sys.path.insert(0, "/home/claude/tierH/toolkit_v053/src")
from lean_humanizer import Lean4ProofParser, Lean4SubprocessChecker, ProofAlignmentVerifier, LocalLLMHumanizerBackend
seed = int(hashlib.sha256(open("PREREG_H.md", "rb").read()).hexdigest()[:8], 16)
surv = json.load(open("survivors.json")); rng = random.Random(seed + 3)
fams = ["rewriting", "structural", "goalbuild", "decision", "other"]
pools = {f: [s for s in surv if s["family"] == f] for f in fams}
for f in fams: rng.shuffle(pools[f])
pick, i = [], 0
while len(pick) < 12 and any(pools.values()):
    f = fams[i % len(fams)]; i += 1
    while pools[f]:
        s = pools[f].pop()
        try: n = len(Lean4ProofParser().parse(open(s["file"]).read()).steps)
        except Exception: continue
        if 1 <= n <= 5: pick.append(s); break
json.dump(pick, open("c2_selection.json", "w"), indent=1)
kinds = ["tactic-quote", "formula", "hyp", "stale", "closure", "other", "tactic-quote", "formula", "hyp", "stale", "method", "other"]
ck = Lean4SubprocessChecker(lean_bin="/tmp/lean-4.36.0-linux/bin/lean", project_dir="/home/claude/mathlib/mathlib4", timeout_sec=900)
v = ProofAlignmentVerifier(compiler=ck); be = LocalLLMHumanizerBackend()
for s, kind in zip(pick, kinds):
    spec = Lean4ProofParser().parse(open(s["file"]).read()); v.prepare(spec)
    p = json.loads(be._build_prompt(spec))
    print(f"#### {s['file'].split('/')[-1][:-5]} [{s['family']}] N-kind={kind} {p['theorem']} ⊢ {p['conclusion'][:200]}")
    print("   hyps:", p.get("hypotheses"))
    for st in p["steps"]:
        gb = " || ".join(g.replace("\n", " ¦ ") for g in (st.get("goals_before") or ["?"]))[:420]
        ga = st.get("goals_after"); ga = "None" if ga is None else (" || ".join(g.replace("\n", " ¦ ") for g in ga)[:360] or "[]")
        print(f"  {st['step_id']} {st['tactic']} :: {st['raw'][:200]} | in={st['introduced_symbols']} ref={st.get('referenced_symbols', [])[:8]}\n     BEFORE: {gb}\n     AFTER: {ga}")
