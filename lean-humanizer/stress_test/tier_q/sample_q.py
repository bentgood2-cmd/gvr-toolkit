"""Tier Q sample: 60 compiling theorems with 1–8 parsed steps, seeded round-robin over families, file-disjoint from
Tiers A–H. Usage: LH_PROJECT=... LH_LEAN_CMD="lake env lean" python3 -I sample_q.py <toolkit_src>"""
import hashlib, json, os, random, shlex, subprocess, sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harvest_c import standalone
from lean_humanizer import Lean4ProofParser
seed = int(hashlib.sha256(open("PREREG_Q.md", "rb").read()).hexdigest()[:8], 16)
EXCL = set(json.load(open("exclude_files.json")))
pop = [c for c in json.load(open("population.json")) if c["path"] not in EXCL]
fams = sorted({c["family"] for c in pop}); rng = random.Random(seed)
pools = {f: [c for c in pop if c["family"] == f] for f in fams}
for f in fams: rng.shuffle(pools[f])
os.makedirs("corpus_real", exist_ok=True)
LEAN_CMD = shlex.split(os.environ.get("LH_LEAN_CMD", "lean")); PROJECT = os.environ.get("LH_PROJECT")
picked, tried, used_files, i = [], 0, set(), 0
while len(picked) < 60 and any(pools.values()):
    f = fams[i % len(fams)]; i += 1
    while pools[f]:
        c = pools[f].pop()
        if c["path"] in used_files: continue
        src = standalone(c)
        try: n = len(Lean4ProofParser().parse(src).steps)
        except Exception: continue
        if not 1 <= n <= 8: continue
        tried += 1
        name = hashlib.sha256((c["path"] + c["name"] + str(c["line"])).encode()).hexdigest()[:12] + ".lean"
        path = os.path.join("corpus_real", name); open(path, "w").write(src)
        try:
            r = subprocess.run(LEAN_CMD + [os.path.abspath(path)], capture_output=True, text=True, timeout=900, cwd=PROJECT)
            ok = r.returncode == 0 and "declaration uses 'sorry'" not in r.stdout
        except subprocess.TimeoutExpired:
            ok = False
        if ok:
            picked.append({**{x: c[x] for x in ("path", "module", "line", "name", "length", "family", "source")},
                           "file": path, "split": "HELD", "n_steps": n})
            used_files.add(c["path"]); break
        os.remove(path)
json.dump(picked, open("survivors.json", "w"), indent=1)
print(f"seed={seed} tried={tried} picked={len(picked)} families={ {f: sum(p['family'] == f for p in picked) for f in fams} }")
