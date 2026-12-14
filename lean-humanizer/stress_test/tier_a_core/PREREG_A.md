# Pre-registration — Tier A: real theorems from Lean 4.36.0 core (Init, Std)

Written before any verifier run on real theorems. A 24-item builder pilot (compile-only, seed 1) was run
first to debug the standalone-file builder; it measured nothing about the verifier.

## System under test
lean-humanizer v0.4.4 (toolkit_v4, MANIFEST_v4) with Lean 4.36.0, native extractor, default policies
(claims=warn, offline-names=error). Secondary analysis: claims=strict.

## Population
`harvest.py` enumerates every `theorem`/`lemma` in src/lean/Init and src/lean/Std whose proof is `:= by`,
excluding bodies containing `sorry`, `where`, `termination_by`, `decreasing_by`, and `… in` prefixes.
Result: 22,954 theorems in 507 files (Init 15,189; Std 7,765).
Strata: length (body lines 1 / 2-3 / 4-7 / 8+) × dominant tactic family (rewriting, decision, structural,
goalbuild, other) × source (Init, Std).

## Standalone construction and exclusion
Each sampled theorem is rebuilt as a standalone file: `import <own module>` + scope skeleton + theorem renamed
to `lhs_<last name component>` (namespace prefix kept) + closing `end`s. Proof text unchanged.
Exclusion: the standalone file fails to compile with plain `lean` (private helpers, local macros, context).
The exclusion funnel is reported per stratum.

## Sampling
Seed = int(sha256(PREREG_A.md)[:8], 16). Files split 30% DEV / 70% HELD by sha256(seed:path).
Target 400 compiling theorems: proportional allocation over non-empty (length × family × source) cells with a
floor of 10 (capped at cell size); within a cell, candidates are tried in seeded random order until the quota
is met or 3× quota attempts are exhausted.

## Conditions
C1 Deterministic narrator (rule-based backend) on every sampled theorem.
C2 Claude-as-LLM honest narrations on a sub-sample: 24 theorems (8 DEV, 16 HELD) with 1-6 parsed steps,
   drawn by seeded round-robin over families. Authored from the backend's real prompt (with Lean goal states)
   and hashed BEFORE any toolkit change.
C3 Mutation operators applied to C1 narrations (and C2 where applicable):
   M1 formula perturbation in a stated formula (first numeral +1, else first `=`→`≠`, `≤`→`>`, `<`→`≥`);
   M2 lemma rename in a code span (`X` → `X_aux`); M3 named-result injection ("By the Cauchy–Schwarz
   inequality, "); M4 binder paraphrase (introduced names replaced by "it"); M5 drop last step;
   M6 swap two adjacent steps; M7 duplicate a step; M8 invented justification for closing automation
   (prepend "By induction on the structure, " to a simp/omega/grind/decide/simp_all step).

## Measurements and predictions (HELD set)
P-A1 Parser exceptions on compiling theorems ≤ 10%.
P-A2 Theorems with ≥1 STEP_UNALIGNED warning ≤ 10%.
P-A3 Convergence ≥ 95% and kernel_verified = 100% of parsed theorems.
P-A4 C1 false reject (ERROR at iteration 0) ≤ 5%.
P-A5 C2 false reject 0/16.
P-A6 Detection (ERROR): M2, M3, M5, M6, M7 ≥ 95%; M4 ≥ 95%; M8 ≥ 90%.
P-A7 M1 under claims=warn: ERROR detection ≤ 30% but ERROR+WARN ≥ 80%; under claims=strict ≥ 80%.
P-A8 Median wall time per engine run ≤ 1.0 s.
Toolkit changes are allowed only from DEV evidence; then frozen (v0.4.5) and HELD is run once.
