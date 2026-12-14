# Tier F — the oracle (v0.5.1) on fresh Mathlib theorems

## Protocol
- `PREREG_F.md` was hashed (04:44 UTC) before any v0.5.1 code existed. v0.5.1 = frozen v0.5.0 + two oracles:
  - an independent second kernel: `leanexport` → `nanoda_bin`, a separate Lean 4 type checker in Rust;
  - a hash-sealed snapshot of every Lean answer, replayable without Lean.
- v0.5.1 was frozen (05:32 UTC) before the corpus was sampled. Seed 1350492390.
- Corpus: the Tier C population minus every file in Tiers B–E. 176 theorems tried, 162 compiled, from 158 files;
  all HELD, run once.
- While building the harness, its smoke test found one bug in the oracle code before the freeze: a sealed
  snapshot shared dictionaries with the recorder, so later queries broke its seal. Fixed, with a regression test.

## Results (162 theorems)
| Prediction | Observed | |
|---|---|---|
| P-F1 second kernel accepts ≥ 98% of Lean-accepted proofs; every non-acceptance withholds | 162/162 [97.7, 100] | ✔ |
| P-F2 K1 tampered proof term rejected 100% (Wilson lower bound ≥ 97%) | **149/150 = 99.3% [96.3, 99.9]**, 12 n/a | **✘** |
| P-F2 K2 custom axiom → certificate withheld 100% | 162/162; second kernel alone also rejects 162/162 | ✔ |
| P-F3 offline replay reproduces the live verdict 100% | 162/162; no unanswered queries | ✔ |
| P-F4 offline replay never passes what live Lean rejects; offline ≥ live per operator | 0 unsound passes / 1,122 mutants [0, 0.3%]; offline ≥ live on every item | ✔ |
| P-F5 second kernel median ≤ 5 s; replay median ≤ 0.2 s | 4.23 s (mean 8.9 s, max 89.6 s at 55,944 declarations); replay 1.8 ms | ✔ |
| P-F6 v0.5.0 behaviour unchanged | false reject 0/162; convergence 100%; both kernels 100% | ✔ |

**5 of 6 predictions confirmed; P-F2 is falsified as written.**

### Why P-F2 failed: the tamper operator, not the kernel
The one "tampered" proof nanoda accepted was `Pi.map'_id_id`. The harness had replaced its proof with the proof
of `Pi.map_id`. The two statements are different expressions, but they are definitionally equal: Mathlib proves
`Pi.map' id p = Pi.map p` by `rfl`. So the swapped term is a valid proof of the target. This was checked
independently: Lean's own kernel accepts the same declaration (`k1_target_with_donor_proof`, exit 0).

The operator assumed "different statement expression ⇒ invalid proof", and that assumption was wrong. Among swaps
that are actually invalid, nanoda rejected 149/149. This is not used to rescue the prediction. The fix for future
tiers is to confirm with Lean that a donor proof is invalid before counting the swap.

### What else the run shows
- Offline replay caught more mutants than live Lean did (M1: 55 vs 51; M11: 59 vs 58). A replay cannot answer a
  question Lean was never asked, so those cases fail as `ORACLE_INCOMPLETE` instead of passing. This is by design.
- The second kernel's cost has a heavy tail. The median is 4.2 s, but the largest dependency closure (55,944
  declarations) took 90 s. With `--second-kernel optional` (the default) every accepted proof pays this cost.
- Snapshots are small (median 3 KiB) and deterministic.

## Deviation from the pre-registration
The pre-registration said a snapshot records the toolkit version. It records the Lean version, the Mathlib
revision, the theorem and every answer, but not the toolkit version. That version is in the certificate, which
pins the snapshot's hash. To be fixed in the next version.

## Threats to validity
- The oracle, the harness and the tamper operator came from one development process, and the operator was flawed
  (see above).
- Both kernels check the same exported terms, so a bug in `lean4export` could hide a kernel bug from both.
- Neither oracle checks the narration's mathematics beyond what the verifier asks Lean.
- For about 45 minutes, a second single-threaded job shared the 2-core machine, which inflates timings. P-F5 held
  anyway.
