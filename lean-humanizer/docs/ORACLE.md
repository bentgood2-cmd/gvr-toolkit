# Oracles: second kernel, snapshots, replay, drift

Since 0.5.1, two backups sit behind Lean's answers. Both are in `src/lean_humanizer/oracle.py`.

1. **An independent second kernel** re-checks every proof Lean accepts, with a type checker written separately from Lean's.
2. **A sealed snapshot** records every answer Lean gave the verifier. The verdict can then be reproduced offline, without Lean, and later Lean or Mathlib versions can be compared against it.

Both **fail closed**: when an oracle cannot give a positive answer, the certificate is withheld.

## 1. Second kernel

### Pipeline
```
proof.lean ──lean -o──▶ LhOracle.olean ──leanexport LhOracle -- <theorems>──▶ export.ndjson ──nanoda_bin──▶ verdict
```

1. The source is written to a temporary module `LhOracle` and compiled with `lean -o`. For Lake projects, `LEAN_PATH` comes from `lake env printenv LEAN_PATH`.
2. `leanexport` (lean4export, export format 3) writes the dependency closure of the file's theorems as NDJSON. The target names are the ones Lean's environment reported during the main check, so namespaces are exact.
3. The export is read back, and every target theorem must be in it.
4. `nanoda_bin`, a Lean 4 kernel in Rust (<https://github.com/ammkrn/nanoda_lib>), checks the export with:
   - permitted axioms `propext`, `Classical.choice`, `Quot.sound`;
   - the Nat and String kernel extensions enabled, as in Lean's kernel.

   Success requires exit code 0 **and** a reported count of "Checked N declarations" with N > 0.

The binaries are looked for next to `lean` first, then on PATH. Tested: lean4export 3.1.0, nanoda_bin 0.4.17, Lean 4.36.0.

### Verdicts and policy

| Verdict | Meaning | Effect on certificate |
|---|---|---|
| `accepted` | nanoda checked N > 0 declarations with no error | recorded (`verdict`, `checker`, `declarations`) |
| `rejected` | nanoda reported a type error or a non-permitted axiom | **withheld**: `SECOND_KERNEL_REJECTED` |
| `incomplete` | compile or export failed, a target is missing from the export, or 0 declarations were checked | **withheld**: `SECOND_KERNEL_INCOMPLETE` |
| `timeout` | over 900 s (`SecondKernelChecker(timeout_sec=…)`) | **withheld**: `SECOND_KERNEL_INCOMPLETE` |
| `unavailable` | `leanexport` or `nanoda_bin` not found | `optional`: recorded, not blocking · `required`: **withheld** (`SECOND_KERNEL_UNAVAILABLE`) |

The second kernel runs only after Lean has accepted the proof. A Lean rejection already blocks.

### Cost
Over 487 Mathlib theorems (Tiers F–H), the median second-kernel time was 4.5 s and the maximum 97.7 s. Time grows with the size of the exported dependency closure: 1,418 declarations for the bundled example, 55,944 for the largest Tier F theorem. The paper plots this. Use `--second-kernel off` when the cost is not worth it, for example during interactive narration.

### What it protects against, and what it does not
- **Protects against** a bug in Lean's own kernel or elaborator that accepts an ill-typed term. A proof term that does not check is rejected by a second implementation.
- **Protects against** axioms that slip past the textual audit. Tier F: a proof made to depend on a custom axiom was withheld 162/162, and nanoda alone rejected all 162.
- **Shares a single point of failure with Lean:** both kernels check the terms `leanexport` writes. A bug in the exporter could hide a kernel bug from both.
- **Does not check the narration.** It checks the proof.

## 2. Oracle snapshots

### Recording
With `--snapshot-out FILE` (or the `RecordingCompiler` wrapper in Python), every answer the live Lean checker gives the verifier is recorded:

| Record | Key | Value |
|---|---|---|
| goal-state analysis | positions queried | the full `LeanCompilerCheckResult` (pass/fail, axioms, tactic goal states, theorem names) |
| plain check | — | the same, from a plain check |
| formula / hypothesis / term probes | `[formula, line, col]` | the set of probe tags (`goal`, `fact`, `refuted`, `hyp_ok`, `term_ok`, `none`, …) |
| name lookups | `[name, after_line]` | true / false |

Records are grouped by the SHA-256 of the source text. Process counts are zeroed, so two runs of the same input give byte-identical snapshots.

### Format (`lean-humanizer-oracle/1`)
```json
{
  "format": "lean-humanizer-oracle/1",
  "lean": "Lean (version 4.36.0, x86_64-unknown-linux-gnu, …)",
  "project_rev": "<git HEAD of --lake-dir, or empty>",
  "toolkit": "0.5.4",
  "theorem": "calc_and_bound",
  "second_kernel": {"verdict": "accepted", "checker": "nanoda_bin 0.4.17", "declarations": 1418,
                    "targets": ["calc_and_bound"], "detail": ""},
  "sources": {"<sha256 of source>": {"analyze": {"<positions>": {…}}, "check": null,
                                     "atoms": {"[\"n ≤ m + 1\", 2, 2]": ["goal"]}, "names": {"[\"Nat.add_zero\", 5]": true}}},
  "sha256": "<seal>"
}
```

**Seal.** `sha256` is the SHA-256 of the canonical JSON of every other field (sorted keys, no whitespace, UTF-8). The seal also goes into the run's certificate, so a certificate pins the exact Lean answers it was based on. A snapshot whose seal does not match is refused on load.

**Size.** Median 3.2 KiB in Tier F.

## 3. Offline replay

```bash
lean-humanizer proof.lean --replay snap.json --narrative-in result.json
```

`SnapshotCompiler` answers the verifier's queries from the snapshot. No Lean is run. The rules:

- The same source text and the same queries reproduce the live verdict exactly (Tiers F–H: 487/487).
- **Any query the snapshot cannot answer** (an edited narration states a new formula, names a new identifier, or the source changed) is recorded as a miss. Each miss adds `ORACLE_INCOMPLETE`, and the run fails. A replay therefore never passes a narration that live Lean was not asked about. Tier F: 0 unsound passes across 1,122 mutated narrations [0, 0.3%]. Replay was never more lenient than live Lean on any item. It was stricter on a few: M1 55 vs 51 caught, M11 59 vs 58.
- The recorded second-kernel verdict is reused. A recorded `rejected` / `incomplete` / `timeout` still withholds.
- Replay forces `--max-repairs 0`: a repair would ask new questions.
- Median replay time: 1.8 ms (Tier F).

## 4. Drift

```bash
lean-humanizer proof.lean --lake-dir ~/mathlib4 --narrative-in result.json --drift-against snap.json
```

The run is live. Afterwards its new snapshot is compared with the stored one, and every difference is printed as `ORACLE_DRIFT: …`:

- metadata: `lean`, `toolkit`, `project_rev`;
- a source in the live run missing from the stored snapshot;
- for every query asked in both: the analysis result's `passed`, `axioms` and `tactics` (goal states), every probe's tags, and every name lookup.

The exit code is 2 if anything drifted. Use it in CI after a toolchain or Mathlib bump: a narration verified against old goal states may no longer describe the new ones.

## Threat model

| Adversary | Covered? |
|---|---|
| An LLM narrator that writes wrong or invented content | Yes, within the scope of [VERIFICATION_CODES.md](VERIFICATION_CODES.md) |
| A proof with `sorry`, custom axioms or `native_decide` | Yes: the axiom audit and the second kernel |
| A bug in Lean's kernel | Yes, unless the same bug is in nanoda or the exporter |
| An edited snapshot or certificate | Yes: the seal and the certificate hash |
| A malicious Lean file with meta-programs that tamper with elaboration, messages or the environment | **No.** The checks run in the same Lean process the file controls. For adversarial proofs, use a checker that replays the environment from `.olean`s in a separate process (for example `lean4checker` or `comparator`), and treat this tool's verdict as advisory |
| A malicious narrator that targets the verifier's text patterns | Partly. The checks are pattern-based; the blind spots are listed in VERIFICATION_CODES.md |

## Python API

```python
from lean_humanizer import (GenerateVerifyRepairEngine, ProofAlignmentVerifier, Lean4SubprocessChecker,
                            RecordingCompiler, SnapshotCompiler, SecondKernelChecker)
from lean_humanizer.oracle import drift

live = RecordingCompiler(Lean4SubprocessChecker(project_dir=None), meta={"lean": "4.36.0", "project_rev": ""})
engine = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=live),
                                    second_kernel=SecondKernelChecker(), second_kernel_policy="optional")
result = engine.run(open("proof.lean").read())
snap = result.oracle_snapshot          # sealed dict; result.oracle_snapshot_sha256 is its seal

offline = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=SnapshotCompiler(snap)), max_repairs=0)
assert offline.run(open("proof.lean").read()).converged == result.converged
```
