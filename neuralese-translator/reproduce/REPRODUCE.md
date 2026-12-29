# Reproducing the neuralese-translator results

Rounds A7–A31 were run in a workspace at `/home/claude`, and every script was frozen by SHA-256 with absolute paths into
it. Editing the paths would break those hashes, so this kit rebuilds the workspace instead: it copies the repository's
round folders back into their original places, downloads the datasets and checkpoints at pinned revisions, and checks
every freeze and every held-out result against what is published.

## What it checks

| Check | Script | Needs | Result on the release |
|---|---|---|---|
| Every round's freeze (51 manifests, A7–A31) matches the files | `verify_freezes.py` | `--data` (and `--models --merge` for the 8 checkpoint entries) | 51 of 51, all 593 entries |
| Every held-out analysis, A7–A31, recomputed by its frozen script from the stored per-problem outputs | `verify_analyses.py` | `--data`; A22 and A23 also `--models coconut_ckpt` | 25 of 25 rounds identical |
| Every number in the paper against the results file | `verify_analyses.py --paper` | nothing more | 399 checks, 0 failures |
| Downloads match the hashes the rounds were frozen with | `setup_workspace.py` | network | all 35 files |
| The two CODI merges reproduce the frozen merged weights | `setup_workspace.py --merge` | 9.3 GB of checkpoints | both identical |
| The test suite passes in the rebuilt workspace | `run_tests.sh` | `--data --models coconut_ckpt colar_ckpt --merge codi_gpt2` (about 6 GB, all public) | 19 of 19 on a CPU with AMX; otherwise the rest pass and the CPU-dependent ones are skipped by name (below) |

"Identical" means the re-run JSON equals the published JSON exactly, to the last digit of every float. One development
file differs in a known way: `a29_a28_results.json` was written 18 minutes before A29's freeze by a draft of
`analyze_a29.py` that did not yet apply predictions, so the frozen script reproduces every number in it and adds a
`predictions` block. The verifier prints this with its reason; it tolerates no other difference.

Not covered: the toy-model rounds A0–A6 run inside the repository and have their own commands (`../REPORT.md`,
`../harness/verify_manifests.py`); the development-set analyses of A16–A31, whose shards were never published; and
re-running the released models themselves (see the last section).

## Steps

You need Linux, Python 3 with the packages in `requirements.txt`, and about 850 MB of disk (340 MB for the rebuilt
folders and datasets, 480 MB for the Coconut checkpoint). The analyses take about 20 minutes on two CPU cores, most of it A14, A22 and A23.

```bash
git clone https://github.com/bentgood2-cmd/gvr-toolkit.git
cd gvr-toolkit
pip install -r neuralese-translator/reproduce/requirements.txt
```

**If you can create `/home/claude`** (a container or a spare VM), put the clone at `/home/claude/gvr-toolkit` and run:

```bash
cd /home/claude
python3 gvr-toolkit/neuralese-translator/reproduce/setup_workspace.py --data --models coconut_ckpt
python3 gvr-toolkit/neuralese-translator/reproduce/verify_freezes.py
python3 gvr-toolkit/neuralese-translator/reproduce/verify_analyses.py --paper
```

**Otherwise**, `in_namespace.sh` runs each command in a private mount namespace. There, a scratch folder of your choice
stands in for `/home`, and this clone is mounted read-only at `/home/claude/gvr-toolkit`. Nothing outside the scratch
folder is written, and the repository cannot be changed by any analysis. It works without root where unprivileged user
namespaces are allowed; elsewhere, run it with `sudo`. Use a `python3` that is not installed under `/home`.

```bash
K=neuralese-translator/reproduce
$K/in_namespace.sh /tmp/nt python3 gvr-toolkit/$K/setup_workspace.py --data --models coconut_ckpt
$K/in_namespace.sh /tmp/nt python3 gvr-toolkit/$K/verify_freezes.py
$K/in_namespace.sh /tmp/nt python3 gvr-toolkit/$K/verify_analyses.py --paper
```

Each script prints one line per manifest or round and ends with a count; the exit status is 0 only if everything passed.
A re-run result that differs is kept as `<name>.rerun` beside the published copy.

## How the layout is rebuilt

`layout.json` maps each workspace folder to its repository folder (for example `/home/claude/a29` to `colar_svamp/`).
The repository stores each folder's outputs in `results/` and `results/shards/`. `setup_workspace.py` copies them back
to the top of the folder, where the scripts wrote them, and refuses if two files would land on the same name. It copies
rather than links, so an analysis that rewrites its results file changes only the scratch copy. When this kit was built,
the rebuilt folders matched the original workspace byte for byte, except for three trimmed log files.

Downloads use `huggingface_hub` at the pinned revision and are checked against `layout.json` before they are moved into
place. For the large files (both datasets and four checkpoints), the SHA-256 that Hugging Face publishes at that revision
was confirmed to equal the frozen one. `meta-llama/Llama-3.2-1B-Instruct` (config and tokenizer only, used by the
CODI-Llama merge) is gated: accept its licence on Hugging Face and set `HF_TOKEN`.

## Re-running the models

```bash
python3 gvr-toolkit/neuralese-translator/reproduce/setup_workspace.py --data --merge    # 9.3 GB, checks both merges
```

That puts every checkpoint where the run scripts expect it, and `verify_freezes.py` then checks all 593 entries. Each
round's run script is in its folder (`run_aN.py`; `codi/run_heldout_resumable.py` for A7–A11), and its pre-registration
amendment and run log give the command. The run scripts skip shards that are already there, so to repeat a round from
scratch, delete its shards in the layout (never in the repository). Model runs take hours
on a CPU, and the kit does not repeat them. Without that step, the checks above show that the published results follow
from the published model outputs under the frozen code, not that the outputs themselves would come out the same.

## Running the tests

The tests read the workspace too, so build it first. Three public checkpoints and the CODI-GPT2 merge are enough; the
gated Llama files are not needed:

```bash
python3 gvr-toolkit/neuralese-translator/reproduce/setup_workspace.py --data --models coconut_ckpt colar_ckpt --merge codi_gpt2
sh gvr-toolkit/neuralese-translator/reproduce/run_tests.sh
```

`run_tests.sh` starts each test in the folder it expects (the `harness/` tests from `neuralese-translator/`, the rest
from their own folders), reports all of them, and exits non-zero if any failed. `--merge codi_gpt2` does only that merge
and downloads only what it needs; plain `--merge` still downloads every checkpoint and does both. The repository's
continuous integration runs exactly these two commands.

**Three tests depend on the CPU.** `coconut/test_latent_runner.py`, `codi_gpt2/test_a14.py` and `svamp/test_a16.py`
re-run CODI-GPT2, whose merged weights are bfloat16, and require the frozen rows exactly, so they depend on which
bfloat16 instructions PyTorch can use. All three reproduce on a CPU with AMX. Limiting oneDNN on that machine shows what
each needs:

| CPU instructions available | `test_latent_runner` | `test_a14`, `test_a16` |
|---|---|---|
| AMX (and AVX512-BF16) | passes, 26 s | pass |
| AVX512-BF16 without AMX (`ONEDNN_MAX_CPU_ISA=AVX512_CORE_BF16`) | stops matching at problem 313 | pass |
| no native bfloat16 (`ONEDNN_MAX_CPU_ISA=AVX2 ATEN_CPU_CAPABILITY=avx2`) | stops matching at problem 313, 303 s | not run here; far slower (below) |

GitHub assigns runners with different CPUs. In CI, one ran about as slowly as the AVX2 case: `test_latent_runner`
stopped matching at problem 313 and `test_a14` timed out after 30 minutes, against 2 here. Another ran at full speed and
failed `test_latent_runner` alone, exactly as without AMX. So `run_tests.sh` now prints the CPU's AMX and bfloat16
support, then skips by name each test the CPU cannot reproduce (`AMX=1` or `BF16=1` forces them). This bears only on
re-running CODI-GPT2: the checks above recompute every analysis from the stored outputs and do not depend on the CPU.

## Corrections found while building this

- `svamp_units/MANIFEST_A17.sha256` was a copy taken 50 seconds before A17's freeze was completed, and it lacked 7 of
  the 26 lines. It is replaced by the frozen manifest (`svamp_units/RUNLOG_A17.md`).
- A27's pre-registration froze a draft of `verify_unique.py` that had never been published. It is now in
  `uniqueness/prereg/`, and `layout.json` puts it back in place.

Neither affects any result. Both are counted in the paper's §7.
