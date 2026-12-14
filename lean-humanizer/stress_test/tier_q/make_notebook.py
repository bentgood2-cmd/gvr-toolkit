import json
def md(s): return {"cell_type": "markdown", "metadata": {}, "source": s}
def code(s): return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}
cells = [
md("""# lean-humanizer v0.5.4 — Tier Q: the deployment LLM (qwen2.5-coder:7b) + human audit

This runs the pre-registered Tier Q protocol (`stress_test/tier_q/PREREG_Q.md`). It is the one tier the Claude workspace
could not run: it needs a GPU and the model registry. The 60 theorems were sampled, compile-checked and hashed there
before the model ever saw them.

**Runtime:** GPU (T4 is enough). About 30 min setup, then about 1–2 h for the 60 theorems.

**Do not edit anything under `tier_q/`.** The manifests are checked before the run; a changed file voids the run."""),
code("""%%bash
set -e
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o /tmp/elan-init.sh
sh /tmp/elan-init.sh -y --default-toolchain leanprover/lean4:v4.36.0 > /tmp/elan.log 2>&1
~/.elan/bin/lean --version"""),
code("""import os
os.environ["PATH"] = os.path.expanduser("~/.elan/bin") + ":" + os.environ["PATH"]
!git clone -q --depth 1 --branch v4.36.0 https://github.com/leanprover-community/mathlib4 /content/mathlib4
!cd /content/mathlib4 && lake exe cache get 2>&1 | tail -3"""),
md("Get the toolkit: clone the repository (once the lean-humanizer pull request is merged into `main`), or set `USE_GITHUB = False` and upload `lean-humanizer-0.5.4.zip`."),
code("""USE_GITHUB = True
import glob
from google.colab import files
if USE_GITHUB:
    !rm -rf /content/gvr-toolkit && git clone -q --depth 1 https://github.com/bentgood2-cmd/gvr-toolkit /content/gvr-toolkit
    TK = "/content/gvr-toolkit/lean-humanizer"
else:
    up = files.upload(); zipname = next(iter(up))
    !rm -rf /content/lh && mkdir -p /content/lh && unzip -q "$zipname" -d /content/lh
    TK = sorted(glob.glob("/content/lh/lean_humanizer_*"))[-1]
TQ = TK + "/stress_test/tier_q"
print(TK)
!cd $TK && LEAN_BIN=$(which lean) python3 tests/test_v054.py 2>&1 | tail -2"""),
code("""# Integrity: toolkit, pre-registration and corpus must match the hashes made before the model ran.
os.chdir(TQ)
!sha256sum -c --quiet MANIFEST_Q_pre.sha256 && sha256sum -c --quiet MANIFEST_Q_corpus.sha256 && echo "pre-registration + corpus OK"
!cd $TK && sha256sum -c --quiet stress_test/tier_q/MANIFEST_Q_toolkit.sha256 && echo "toolkit OK" """),
md("### The model"),
code("""!curl -fsSL https://ollama.com/install.sh | sh > /tmp/ollama_install.log 2>&1; tail -2 /tmp/ollama_install.log
import subprocess, time, json, urllib.request
ollama = subprocess.Popen(["ollama", "serve"], stdout=open("/tmp/ollama.log", "w"), stderr=subprocess.STDOUT); time.sleep(5)
!ollama pull qwen2.5-coder:7b 2>&1 | tail -1
req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps({"model": "qwen2.5-coder:7b", "stream": False, "format": "json",
      "messages": [{"role": "user", "content": "Return {\\"ok\\": true} as JSON."}]}).encode(), headers={"Content-Type": "application/json"})
print(json.load(urllib.request.urlopen(req, timeout=300))["message"]["content"])"""),
md("### HELD run — exactly once\nRecords everything per theorem in `held_Q.json`, one snapshot per certified run in `snapshots/`, and writes `audit_blind.csv` + `audit_key.json`."),
code("""!sha256sum -c --quiet MANIFEST_Q_pre.sha256 && date -u > RUN_STARTED_UTC.txt && cat RUN_STARTED_UTC.txt
env = dict(os.environ, LH_LEAN_BIN="lean", LH_PROJECT="/content/mathlib4", LH_PREREG="PREREG_Q.md",
           LH_LLM_ENDPOINT="http://127.0.0.1:11434/api/chat", LH_LLM_MODEL="qwen2.5-coder:7b", LH_LLM_TIMEOUT="300")
p = subprocess.run(["python3", "-I", "runner_q.py", TK + "/src", "held_Q.json"], env=env, capture_output=True, text=True)
print(p.stdout[-3000:], p.stderr[-3000:])"""),
code("!python3 analyze_q.py held_Q.json"),
md("""### Human audit (P-Q3, P-Q4, P-Q5)
`audit_blind.csv` has one row per narrated step: the Lean step, the goal before it, and the model's prose. The
verifier's verdict and whether the row is a first draft or a certified narration are hidden (`audit_key.json`).

1. Give a copy of `audit_blind.csv` to each of two people who read Lean. Do not show them `audit_key.json`.
2. Each fills `faithful_Y_N` independently: **Y** if the prose is a correct account of what that step does, **N** otherwise.
3. Upload the two filled copies as `rater_A.csv` and `rater_B.csv`, then run the next cell."""),
code("""up = files.upload()
!python3 kappa_q.py rater_A.csv rater_B.csv audit_key.json"""),
code("""!zip -q -r tierQ_results.zip RUN_STARTED_UTC.txt held_Q.json audit_blind.csv audit_key.json snapshots rater_*.csv 2>/dev/null
files.download("tierQ_results.zip")"""),
]
nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"},
      "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 0}
json.dump(nb, open("lean_humanizer_tierQ_qwen.ipynb", "w"), indent=1, ensure_ascii=False)
print(len(cells), "cells")
