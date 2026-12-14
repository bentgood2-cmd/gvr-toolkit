"""Stratified sampling of compiling real theorems (protocol in PREREG_A.md)."""
import hashlib, json, os, random, subprocess, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harvest import standalone
LEAN = "/tmp/lean-4.36.0-linux/bin/lean"
seed = int(hashlib.sha256(open("PREREG_A.md", "rb").read()).hexdigest()[:8], 16)
pop = json.load(open("population.json"))
def split(path):
    return "DEV" if int(hashlib.sha256(f"{seed}:{path}".encode()).hexdigest()[:8], 16) % 100 < 30 else "HELD"
cells = defaultdict(list)
for c in pop:
    cells[(c["length"], c["family"], c["source"])].append(c)
TARGET, N = 400, len(pop)
quota = {k: min(len(v), max(10, round(TARGET * len(v) / N))) for k, v in cells.items()}
rng = random.Random(seed)
os.makedirs("corpus_real", exist_ok=True)
funnel, survivors = Counter(), []
for k in sorted(cells):
    cand = cells[k][:]; rng.shuffle(cand)
    got = tries = 0
    for c in cand:
        if got >= quota[k] or tries >= 3 * quota[k]:
            break
        tries += 1
        cid = f"R{len(survivors) + sum(funnel[x] for x in funnel if x[1] == 'fail'):05d}"
        src = standalone(c)
        path = f"corpus_real/{hashlib.sha256((c['path'] + c['name'] + str(c['line'])).encode()).hexdigest()[:12]}.lean"
        open(path, "w").write(src)
        r = subprocess.run([LEAN, path], capture_output=True, text=True, timeout=300)
        if r.returncode == 0 and "declaration uses 'sorry'" not in r.stdout:
            got += 1
            survivors.append({**{x: c[x] for x in ("path", "module", "line", "name", "n_body", "length", "family", "source")},
                              "file": path, "split": split(c["path"]), "cell": "|".join(k)})
            funnel[(k, "ok")] += 1
        else:
            os.remove(path); funnel[(k, "fail")] += 1
json.dump(survivors, open("survivors.json", "w"), indent=1)
ok = sum(v for (k, s), v in funnel.items() if s == "ok"); fail = sum(v for (k, s), v in funnel.items() if s == "fail")
print(f"seed={seed} cells={len(cells)} quota_total={sum(quota.values())} tried={ok+fail} compiled={ok} excluded={fail} ({100*fail/(ok+fail):.1f}%)")
print("split:", Counter(s["split"] for s in survivors), "files:", len({s['path'] for s in survivors}))
print("by family:", Counter(s["family"] for s in survivors)); print("by length:", Counter(s["length"] for s in survivors))
json.dump({"|".join(k) + ":" + s: v for (k, s), v in funnel.items()}, open("funnel.json", "w"), indent=1)
