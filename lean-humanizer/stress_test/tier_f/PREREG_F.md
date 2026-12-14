# Pre-registration — Tier F: the oracle (toolkit v0.5.1)

Written before any v0.5.1 code exists. The user asked for "a self-contained oracle, as a backup it can check against".
v0.5.1 = frozen v0.5.0 + two oracles. Nothing else changes; any other change voids this pre-registration.

Feasibility work done before writing this (disclosed): on one Tier E DEV theorem and two core-Lean toy files I ran
`lean -o` → `leanexport` → `nanoda_bin` by hand. Closure of the DEV theorem: 1,488 declarations, checked in 0.3 s.
A tampered proof term and an unpermitted axiom were both rejected (exit 101). An export with 0 declarations was
reported as "no typechecker errors", exit 0: the wrapper must fail closed on that.

## Oracle 1: independent second kernel
After Lean's kernel accepts a proof, the toolkit compiles the original (probe-free) source to an .olean, exports the
dependency closure of every declared theorem with `leanexport` (lean4export 3.1.0) and re-checks it with `nanoda_bin`
0.4.17, an independent type checker written in Rust (not Lean's C++ kernel), with permitted axioms = the toolkit's
allowed axioms (propext, Classical.choice, Quot.sound).
Fail-closed rules: nanoda exit ≠ 0, timeout, an export missing any target theorem, or 0 declarations checked →
the certificate is withheld (`SECOND_KERNEL_REJECTED` / `SECOND_KERNEL_INCOMPLETE`). If the tools are absent, policy
decides: `required` withholds, `optional` (default) records "second kernel: not run" in the certificate.

## Oracle 2: hash-pinned snapshot ("Lean in a box")
A live run writes a self-contained JSON snapshot: toolkit, Lean and Mathlib versions; source SHA-256; per-step goal
states; axiom records; kernel and second-kernel verdicts; every name-resolution answer and every probe answer the
verifier used. The snapshot is pinned by its own SHA-256 (recorded in the certificate).
`SnapshotCompiler` answers the verifier's Lean queries from the snapshot alone (no Lean needed). Any query the
snapshot cannot answer is recorded; if there is at least one, verification fails with `ORACLE_INCOMPLETE` (ERROR),
so an offline replay can never pass a narration that live Lean was not asked about.
Uses: (a) anyone can re-check a certificate without Lean; (b) drift check: run live and replay the snapshot,
and report any disagreement (`ORACLE_DRIFT`) — e.g. after a Lean or Mathlib upgrade.

## Corpus
Tier C population minus every file sampled in Tiers B, C, D, E. Seed = int(sha256(PREREG_F.md)[:8],16).
Same strata and compile filter as Tier E; target 150 HELD theorems (no DEV split: v0.5.1 is frozen before the
sample exists; bugs found here are reported, not fixed, and go to v0.5.2 with a fresh tier).

## Conditions (per theorem)
K0  genuine proof → both kernels.
K1  tampered export: the target theorem's proof term replaced by the proof term of another theorem in the same
    closure whose statement differs → nanoda.
K2  same file + `axiom lh_cheat : False` and a theorem proved by `lh_cheat.elim` → full toolkit pipeline.
S0  C1 narration, live run → snapshot → offline replay of the same narration.
S1  M1–M11 mutations of the C1 narration, judged live and by offline replay of the C1 snapshot.

## Predictions
P-F1 Second kernel agrees with Lean on genuine theorems: accepted ≥ 98% of K0; every non-acceptance is a
     withheld certificate (never a pass), and each is reported with its cause.
P-F2 K1 rejected 100% (Wilson lower bound ≥ 97% at n ≥ 120). K2 certificate withheld 100%.
P-F3 S0: offline replay reproduces the live verdict (pass/fail and the set of ERROR codes) on 100% of theorems.
P-F4 S1: offline replay never passes a mutated narration that live Lean rejects (0 unsound passes), and
     offline ERROR detection (incl. ORACLE_INCOMPLETE) ≥ live ERROR detection for every operator.
P-F5 Cost: second kernel median ≤ 5 s per theorem (compile + export + check); offline replay median ≤ 0.2 s.
P-F6 v0.5.0 behaviour unchanged: C1 false reject ≤ 2%, kernel 100%, convergence ≥ 97%.

## Threats (stated in advance)
- I build the oracle and write the harness; the tamper operator is mine.
- nanoda and Lean share the export format (lean4export), so an exporter bug could hide a kernel bug from both.
- Both oracles inherit Lean's elaborator: they check the term Lean produced, not the narration's mathematics.
