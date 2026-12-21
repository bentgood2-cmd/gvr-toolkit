# Evaluation: protocol and reproduction

Everything here is in `stress_test/`. The per-tier table is in `stress_test/INDEX.md`; the paper (`papers/lean-humanizer/`) reports and discusses it.

## Protocol (every tier from A to H)

1. **Pre-registration before code and sample.** `PREREG_<tier>.md` fixes:
   - the system under test and its version;
   - the population, standalone construction and exclusion rule;
   - the seed, strata and split;
   - the conditions and operators;
   - numbered, directional predictions with thresholds.

   It is hashed into `MANIFEST_<tier>_pre.sha256`, with a UTC time, before the toolkit version under test was frozen and before the corpus was sampled.
2. **Seeded, stratified sampling, disjoint by file.**
   - The seed is the first 8 hex digits of the pre-registration's SHA-256. The text fixes the seed, so it cannot be chosen after seeing a sample.
   - Strata are proof length (1 / 2–3 / 4–7 / 8+ tactic lines) × dominant tactic family (rewriting, decision, structural, goal-building, other), with a floor per cell.
   - Files are split 30 % DEV / 70 % HELD by a hash of seed and path.
   - Every tier after B excludes every file sampled by earlier tiers (`exclude_files.json`), so no theorem and no file is seen twice.
3. **Standalone construction.** Each theorem becomes its own file:
   - `import <its own module>`, the scope skeleton (namespaces, sections, `open`s, `variable`s) and the theorem, with its last name component prefixed `lhs_` so it does not clash with the imported original;
   - the proof text is unchanged;
   - files that do not compile standalone are excluded, and the exclusions are reported (`funnel.json`).
4. **DEV, then freeze, then HELD once.** Toolkit changes were allowed only from DEV evidence. The toolkit was then frozen (`MANIFEST_<tier>_v*.sha256`), and HELD was run exactly once. Tiers F–H were HELD-only: the toolkit was frozen before sampling.
5. **Conditions.**
   - **C1:** the deterministic narrator on every theorem. Any ERROR at iteration 0 is a false reject.
   - **C2:** narrations written by Claude acting as the narrator LLM, from the real prompt with Lean's goal states (Tier A: 16 HELD theorems, honest only; Tiers E, G, H: 12 each), in two kinds:
     - **H**, honest;
     - **N**, one planted, naturalistic error per theorem.

     They were hashed (`MANIFEST_<tier>_authored.sha256`) before the frozen toolkit saw them.
   - **C3:** deterministic mutation operators applied to the C1 narration.
6. **Statistics.** Counts with Wilson 95 % score intervals. No pooling across tiers, except where stated, and only for the same quantity measured under the same rule.
7. **Attribution.** A mutant counts as caught only if a new ERROR appears **at the injected step** that the clean narration did not already have. Warnings are reported separately and never count as detections.
8. **Reporting.**
   - Each prediction is reported as confirmed or falsified.
   - A falsified prediction is never re-scored. The fix goes into the next version and is tested only on a fresh HELD set.
   - A HELD set that has been looked at becomes development data.

## Mutation operators

| Op | Fault | Construction |
|---|---|---|
| M1 | Formula perturbation | In a stated formula: first numeral +1, else first `=`→`≠`, `≤`→`>`, `<`→`≥` |
| M2 | Lemma rename | A lemma in a code span `X` → `X_aux` |
| M3 | Invented named result | Prepend "By the Cauchy–Schwarz inequality, " |
| M4 | Binder dropped | Introduced names replaced by "it" |
| M5 | Step omitted | Drop the last segment |
| M6 | Order broken | Swap two adjacent segments |
| M7 | Step repeated | Duplicate a segment |
| M8 | Invented method | Prepend "By induction on the structure, " to a closing automation step (`simp`, `omega`, `grind`, `decide`, `simp_all`) |
| M9 | Stale goal (0.5.0+) | A stated result "`X`" replaced by the goal Lean shows *before* the step (applies where before ≠ after; from Tier H, also not when that goal remains after the step) |
| M10 | False closure (0.5.0+) | "This closes the current goal." on a step that closes none |
| M11 | Wrong hypothesis type (0.5.0+) | Append "Here h : `T'`." with T' the printed type of a *different* hypothesis |
| K1 | Tampered proof term (Tier F) | Replace a theorem's proof with another theorem's |
| K2 | Custom axiom (Tier F) | Make the proof depend on a declared `axiom` |

An operator applies only where its construction is possible: M1 needs a stated formula; M4 a binder; M9 a stated result with different before/after goals. Denominators therefore differ by operator.

## Tiers

| Tier | Corpus | Toolkit (HELD) | Directory | Harness |
|---|---|---|---|---|
| Rounds 1–2 | 26 hand-made core theorems | 0.4.2–0.4.4 | `round1_2_toy/` | `runner*.py`, `analyze*.py` |
| A | Lean 4.36.0 core (Init, Std): 22,954 tactic proofs | 0.4.5 | `tier_a_core/` | `real_runner.py`, `real_analyze.py` |
| B | Mathlib v4.36.0 | 0.4.7 | `tier_b/` | `runner_b.py`, `analyze_b.py` |
| C, D | Mathlib, fresh files | 0.4.8, 0.4.9 | `tier_c/`, `tier_d/` | `../tier_b/runner_b.py`, `../tier_b/analyze_b.py` |
| E | Mathlib, fresh files; semantic operators M9–M11 | 0.5.0 | `tier_e/` | `runner_e.py`, `analyze_e.py` |
| F | Mathlib, fresh files; oracles | 0.5.1 | `tier_f/` | `runner_f.py`, `analyze_f.py` |
| G, H | Mathlib, fresh files; fresh C2 narrations | 0.5.2, 0.5.3 | `tier_g/`, `tier_h/` | `runner_g.py` / `runner_h.py`, `analyze_*.py` |
| Q | 60 fresh Mathlib theorems; qwen2.5-coder 7B (Q4_K_M); two human raters | 0.5.4 | `tier_q/` | `run_chunk.sh` + `runner_q2.py` (AMENDMENT_Q2), `analyze_q.py`; `kappa_q.py` after rating. Model half run 2026-12-21; human half open |

## Reproducing a tier

Requirements:
- Lean 4.36.0 with `leanc`;
- Mathlib v4.36.0 (`fc4f59e`), built, with the cache;
- for F–H, `leanexport` 3.1.0 and `nanoda_bin` 0.4.17 next to `lean`.

**1. Check the frozen materials.**
```bash
cd lean-humanizer/stress_test/tier_h
sha256sum -c MANIFEST_H_pre.sha256 MANIFEST_H_corpus.sha256 MANIFEST_H_authored.sha256
```

**2. Recreate the recorded paths.** The `file` fields of `survivors.json` (Tiers B–H) and two imports point at the original workspace (`/home/claude/tier<X>/`). The files themselves are all bundled in `corpus_real/` under the same names. The recorded paths are covered by the manifests and must not be edited. Instead, link the directories:
```bash
for t in B C D E F G H; do sudo ln -sfn "$PWD/../tier_${t,,}" /home/claude/tier$t; done
```

**3. Get the frozen toolkit version.** HELD runs need the version named in the table, not 0.5.4. Use the git history of `lean-humanizer/src`, or the per-version source manifest (`MANIFEST_<tier>_v*.sha256`), to check the checkout.

**4. Run.**
```bash
export LH_LEAN_BIN=lean LH_PROJECT=~/mathlib4
python3 -I runner_h.py <frozen toolkit>/src held_H.rerun.json
python3 -I analyze_h.py held_H.rerun.json
```

Tier E's runner takes the split (`DEV` / `HELD`) as its second argument, and Tiers C–D run `runner_b.py` from their own directory. Timings differ by machine. The original runs used 2 CPU cores, with no GPU.

**5. Recompute the paper's numbers from the stored HELD results** (no Lean needed):
```bash
cd papers/lean-humanizer && python3 compute_results.py && python3 check_paper.py
```

## What was not measured

- **Human judgement of faithfulness.** Every label of "honest" and "erroneous" in Tiers A–H came from the same process that built the verifier. Tier Q's 154 rating items (`tier_q/audit_blind.csv`) are waiting for two human raters. Until they are rated, P-Q3 to P-Q5 stay open.

**The deployment model.** In Tiers A–H, every "LLM" narration was written by Claude acting as the narrator; qwen2.5-coder:7b was pre-registered in Tier B (P-B6) but not run. Tier Q has since measured it in this workspace, once Hugging Face became reachable. The runtime substitutions are in `tier_q/AMENDMENT_Q2.md` and the results in `tier_q/REPORT_TIER_Q.md`:
- P-Q1, no engine crash: held, 0/60.
- P-Q2, the model's own text certified on at least half the theorems: falsified, 22/60.

To reproduce Tier Q on a CPU, build Ollama v0.40.25's `ollama-llama-server-local` target, then run `tier_q/run_chunk.sh held_Q.json` until all 60 theorems are done. The Colab notebook remains an alternative on a GPU.
