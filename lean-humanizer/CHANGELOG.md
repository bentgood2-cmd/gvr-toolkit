# Changelog

## [0.5.4] - 2026-12-14
From Tier H (now development data). The toolkit for Tier Q (deployment LLM + human audit, run in Colab).
### Fixed
* **Arm binders are judged in their own branch.** A name bound by `| add_two n ih1 ih2 =>` was compared with the *next* step's context, which can be another branch where the same name has another type. This rejected one of the 12 honest Tier H narrations (P-H3 falsified). The after-state of a step is now taken from the next step only if that step continues the same goal.
* **Terms continued on a later line** (`let f : T :=` followed by a structure literal at the same column; an open `[` list continued on a shallower line) were split into bogus steps (`STEP_UNALIGNED`). Lines are joined while a bracket is open or a line ends with `:=`.

## [0.5.3] - 2026-12-14
Misses found on Tier E HELD, Tier F and Tier G (all development data now).
### Fixed
* **Quoted tactic code** headed by tactics outside the old list (`wlog`, `lift`, `choose`, `by_cases!`, `replace`, `simp_rw`, …) or by the step's own tactic is checked as code (`MISQUOTED_CODE`), not probed as a formula. A misquoted `wlog hx : 1 ≤ x` was only a warning before.
* **Formulas with anonymous constructors** (`f x = ⟨y, ⋯⟩`) are now checked; they were skipped entirely, so a flipped relation in such a goal passed.
* **Let-bound types:** `x : T := v` in prose is judged as `x : T`.
* **Hole alternatives** (`| cons a t ih => ?_`) no longer raise `STEP_UNALIGNED`.
* **Snapshots record the toolkit version** (a deviation from PREREG_F, reported in Tier F).
### Stress-test operators (harness, not toolkit)
* M9 no longer counts as a miss a case where the "stale" goal is still one of the goals after the step: all six M9 misses in Tiers E–G were such cases (the mutant named a real remaining goal).
* K1 (Tier F): a donor proof can be definitionally valid; future tamper tests must confirm invalidity with Lean first.

## [0.5.2] - 2026-12-14
False rejects of honest narrations found on Tier E HELD (2/12; prediction P-E6 falsified). Tier E HELD is now development data.
### Fixed
* **Probe retries run until the probes parse.** Lean reports only the first parse error in a tactic block, and everything after it is skipped. v0.5.0–0.5.1 retried once, so a second unparseable hypothesis description kept a skipped probe, and that probe read as a failed `guard_hyp` (`HYP_MISDESCRIBED` on honest prose). Unparseable claims are now dropped and the rest re-run, up to 4 passes; past that, nothing gets a verdict.
* **Unquoted hypothesis descriptions:** a comma that closes a binder (`hv : ∃ x, ¬v ⬝ᵥ x = 0`) stays in the formula. Text containing words that are not Lean names in this proof ("n < 3 holds trivially") is not judged. "means" ends the formula.
* **Dot-notation lemmas:** prose may name the lemma a dot-notation call resolves to (`f_cont.exists_contMDiff_approx_and_eqOn` → `exists_contMDiff_approx_and_eqOn`); it was called hallucinated (also in v0.4.9).

## [0.5.1] - 2026-12-14
Oracles: a backup that the verdicts can be checked against. Pre-registered in `stress_test/tier_f/PREREG_F.md` before this code existed.
### Added
* **Independent second kernel** (`SecondKernelChecker`, `--second-kernel optional|required|off`). After Lean accepts a proof, the file is compiled to an .olean, the dependency closure of its theorems is exported with `leanexport` (lean4export 3.1.0) and re-checked by `nanoda_bin` 0.4.17, a separate Lean 4 type checker written in Rust. Fails closed: a rejection, a timeout, an export missing a target theorem, or "0 declarations checked" withholds the certificate (`SECOND_KERNEL_REJECTED` / `SECOND_KERNEL_INCOMPLETE`). Missing tools: recorded as not run (`optional`, default) or withheld (`required`). Verdict, checker and declaration count go into the certificate.
* **Hash-pinned oracle snapshot** (`RecordingCompiler`, `--snapshot-out`). Every answer Lean gave the verifier (goal states, kernel + axiom audit, formula / hypothesis probes, name resolution, second-kernel verdict) is written to one JSON file sealed by its SHA-256; the hash goes into the certificate. Snapshots are deterministic: two runs give the same hash.
* **Offline replay** (`SnapshotCompiler`, `--replay SNAPSHOT --narrative-in RESULT.json`): re-verifies a narrative with no Lean installed. A query the snapshot cannot answer fails the run (`ORACLE_INCOMPLETE`), so a replay never passes something Lean was not asked. An edited snapshot is refused (hash mismatch).
* **Drift check** (`--drift-against SNAPSHOT`): run live and list every answer that differs from a stored snapshot (e.g. after a Lean or Mathlib upgrade); exit code 2 on drift.
### Fixed (found while building it)
* A sealed snapshot shared dictionaries with the recorder, so later queries changed it and broke its seal (found by the Tier F harness smoke test; `test_v051.py`).

## [0.5.0] - 2026-12-14
Semantic checks against Lean's goal states. Developed on Tier E DEV (72 Mathlib theorems); Tiers A–D are development data.
### Added
* **`STALE_GOAL`:** a formula the prose gives as the step's *result* ("the goal becomes `X`", "leaves the goal `X`", "into `X`") must not be the goal Lean shows *before* the step.
* **`CLOSURE_MISMATCH`:** prose that says a step closes the goal is an error when Lean shows as many goals after the step as before.
* **`HYP_MISDESCRIBED`:** a hypothesis described with a type (`h : T`, "h states T") must have that type. Checked textually against Lean's printed context, else in place with `guard_hyp h : T` (reducible defeq). A name the step introduces is judged against the state *after* the step (it may shadow an older binding). Unreadable types give no verdict, unless the text is another hypothesis's printed type.
* **`DIRECTION_MISMATCH`:** prose that says a rewrite runs backwards / right-to-left (or forwards) must match the `←` arrows of the rewrite list.
### Fixed
* Parser: in `| ctor x y =>` and inline `with | tag x =>`, the constructor / case tag is no longer taken for a binder (it was demanded as an "unmentioned binder"); `next x y =>` binds all names.
* Parser: `suffices T by tac` / `have T from e`: the tail is scanned for referenced lemmas (a cited `simpa [decode₂_eq_some]` lemma was called hallucinated), and the anonymous `this` is bound; `suffices n + 0 = n` no longer binds `n`.
* Verifier: "contradiction" is grounded when the goal before the step is `False`.
* Probes: a parse error is attributed to the probe whose text contains it; a co-located well-formed probe is no longer discarded with it.

## [0.4.9] - 2026-12-14
### Fixed — soundness on Mathlib
* Probe traces are matched only as whole output lines. Mathlib's linters echo the probe *source*, which contains `trace "LHG0:ran"`; v0.4.4–0.4.8 matched that echo, so probes that never ran read as run, and on Mathlib a false formula could be judged "supported". The core-Lean tiers were unaffected, because core does not echo the source. Found on Tier C HELD (`star A * A = 2` read as supported); `test_v049.py`. On Tier C DEV, formula mutants caught as errors went from 89% to 100%.

## [0.4.8] - 2026-12-14
Found on real Mathlib theorems (Tier B HELD, now development data; Tier C DEV) and on Tier A HELD.
### Fixed
* **Axiom audit no longer guesses names.** The extractor reads every theorem's axioms from Lean's environment (`Lean.collectAxioms`, the function behind `#print axioms`). Regex scope tracking had missed `noncomputable section`, closed the namespace early, and rejected a valid Mathlib proof. The fallback path's scope regex also knows `noncomputable`/`public` sections.
* **`<;>`-leading lines** continue the previous step (deferred since Tier A; now dev evidence).
* **Performance:** the extractor pretty-prints goals only at the parsed steps' positions. On Mathlib this cut outliers from 209 s to 1.7 s and 48.6 s to 2.4 s, and Tier C DEV mean from 6.8 s to 2.2 s, with goals still attached to every step.
### Added
* **`MISSTATED_FORMULA`:** a quoted formula one flipped relation or one changed numeral away from a hypothesis or goal Lean printed at that step, and not supported by Lean, is an error. It covers goals Lean prints with elided proof terms (`⋯`), which cannot be re-parsed or probed. A context where Lean proves everything (vacuous) does not excuse such a misquote. True weaker restatements (e.g. `a ≤ b` from `a < b`) still pass.

## [0.4.7] - 2026-12-13
Found on real Mathlib theorems (Tier B DEV, Mathlib v4.36.0).
### Fixed
* An auto-param default in a signature, e.g. `(hi : i < n := by lia)`, was taken for the start of a tactic proof. The parser then narrated signature fragments as steps; on term-mode proofs it "verified" nonsense. `:= by` / `:=` now count only at bracket depth 0, so such term-mode proofs are correctly refused (`test_v047.py`).

## [0.4.6] - 2026-12-13
Found by running real theorems: 22,954 tactic proofs in Lean 4.36.0 core (Init/Std), of which 557 were sampled.
Every fix has a regression test that failed on the previous version.
### Fixed (0.4.5, from the Tier A DEV split)
* The narrator's own goal notes were rejected: names Lean printed (`mk`, `toList`, `l₁.length`) were treated as hallucinations. Names Lean printed for this proof are now grounded; unqualified names resolve inside the theorem's namespaces; projections of locals (`h.symm`) are elaborated in context, so fake ones (`hf.apply_eq`) still fail.
* Trailing `'`/`?`/`!` were dropped from identifiers in plain prose.
* `<*>`, `<$>`, `>>=` … were read as relations. An unparseable probe was misread as "refuted", giving a false `FALSE_CLAIM`.
* **Soundness:** a probe that throws aborted the rest of the tactic block, so later probes never ran, and the "no error in span" rule read them as proven. Every probe now needs positive trace evidence that it ran. Probes that fail to parse are dropped and the rest are re-run once.
* `match h : e with` now binds `h`.
### Added
* `MISQUOTED_CODE`: quoted tactic code must occur in the proof (printed goal text is exempt).
### Fixed (0.4.6, from the Tier A HELD run; to be confirmed on the fresh Tier B corpus)
* `#print axioms` could show `Classical.choice` as `choice` under `open Classical`, which rejected a valid proof. It is now printed with `pp.fullNames`.
* `?` inside identifiers (`get?ₘ_eq_…`) split names.
* A cited prefix of a used name (`BitVec.not_lt` for `BitVec.not_lt.mp`) is grounded.
* "the list lemmas" matched the named-result check (missing word boundary).
* Parser: alternative-only match arms (`| [], _` sharing the next RHS) are no longer steps; `rename_i` (also after `<;>`) binds names; `fun` binders are grounded. `FORWARD_REFERENCE` ignores names that occur in the step itself.
### Known, not fixed
* Lines that begin with `<;>` (continuing the previous combinator) become separate steps. This was seen only on HELD, never on DEV, so by protocol it is deferred.

## [0.4.4] - 2026-12-13
### Added
* **Lean-grounded goal states.** A bundled extractor (`lean/lh_extract.lean`, modelled on leanprover-community/repl's InfoTree walk) returns, in one Lean run, the kernel check, the `#print axioms` audit, and every tactic's goals before/after. Steps get `goals_before` / `goals_after`; the LLM prompt includes them; the deterministic narrator states the real resulting goal.
* **Formula claims checked by Lean** (`FALSE_CLAIM` error / `UNVERIFIED_CLAIM` warning). Formulas in prose (code spans, `X` is `Y`, inline formulas over the theorem's symbols) are probed in place, before the step and before the next one: the goal, provable from context, or refutable. Claims already printed by Lean are settled without a probe. Vacuous contexts are not flagged. `--claims strict` makes unverified claims blocking.
* **Named-result grounding** (`UNGROUNDED_CITATION`). "By the X theorem/law/principle…" must be embodied by the step (e.g. excluded middle ← `by_cases`; transitivity ← `calc`/`omega`); results named after people or absent from the proof are rejected.
* **Parser self-check** (`STEP_UNALIGNED` warning) against Lean's own tactic positions; step columns are now exact.
* **Offline policy** `--offline-names warn` (`UNRESOLVED_SYMBOL` warning) for running without Lean.
### Performance
* Extractor is compiled once per toolchain to a native binary (cached; `-rdynamic` as Lake's `supportInterpreter`): 0.31 s vs 1.53 s for `lean --run`. Claim probes and name resolution share one Lean run. Measured on 26 theorems: 0.29 s median per engine run (v0.4.3: 0.20 s) for kernel check + axiom audit + goal states + claim checks.
### Fixed
* Probe design: Lean *logs* failures inside a nested `by` (error recovery admits the `have`), so `first`-based probes read failures as successes. Probes now succeed iff no error lands in their span. Every attempt ends in `done`.

## [0.4.1] - 2026-12-13
### Fixed
* Parser: files with `import`/`open`/`namespace` preambles were rejected as malformed headers.
* Parser: a second declaration in the file was parsed as tactic steps of the first. Body now ends on dedent; `--theorem NAME` selects a declaration.
* Parser: `example`, attributes (`@[simp]`), modifiers (`private`, …) and inline `:= by tac` now parse.
* Parser: `<;>` was split on its `;` into two bogus steps.
* Parser: multi-tactic `| arm =>` bodies and bullet blocks collapsed into one step; grouping is now column-based. Arm binders bind once, on the first step of the arm.
* Parser: nested `/- -/` comments, binders with nested parentheses, and line numbers after block comments.
* Parser: `rintro`/`rcases`/`obtain` patterns (`⟨x, hx⟩`, `hp | hq`, `-`), `have :` (→ `this`), `by_cases h :`, `set … with`, `case`/`next` arms, `induction … generalizing`.
* Verifier: duplicated segments passed with 100% coverage (`DUPLICATE_SEGMENT`).
* Verifier: binder check was a raw substring test (`h` matched the "h" in "the"); now a whole-identifier match against the prose.
* Verifier: identifiers written as `code` in prose but not cited were never checked (`HALLUCINATED_SYMBOL`).
* Verifier: no scoping; a symbol could be cited before the step that introduces it (`FORWARD_REFERENCE`).
* Verifier: a `sorry` proof converged and got a certificate when `--check-lean` was off (`UNFINISHED_PROOF`, always on).
* Verifier: Lean ran once per repair iteration (up to 6× per file); results are now cached per source.
* Engine: loop stops immediately when only source-level faults remain (repairing prose cannot fix a broken proof).
* Checker: `sorry`/`admit` guard false-positived on comments and identifiers (`sorry_free`, `readmit`).
* Checker: crashed with `FileNotFoundError` when only `lake` was on PATH without a project dir.
* Checker: exit code 0 with `declaration uses 'sorry'`, custom `axiom`s, or `native_decide` was accepted. Now appends `#print axioms` and only allows `propext`, `Classical.choice`, `Quot.sound`; fails closed if audit output is missing.
* LLM backend: a model that kept failing verification blocked convergence; after `fallback_after` (default 2) LLM repairs, the deterministic backend takes over. Repair prompts now include the previous segments.
### Added
* `GVRResult.kernel_verified`; kernel status and axioms are now part of the certificate payload.
* CLI prints Lean status (`not-run` / `SKIPPED` / `verified` / `REJECTED`) and findings; `--strict-lean` exits non-zero unless kernel-verified.
* `tests/test_regressions_041.py` (31 tests; 27 fail on 0.4.0).
* `tests/test_lean_integration.py`: 11-case corpus against a real Lean toolchain (verified on Lean 4.36.0); skipped when Lean is absent. Covers clean proofs plus `sorry`, custom `axiom`, `native_decide`, a type error, and a theorem depending on an axiom-backed helper.

## [0.4.0] - 2026-12-13
### Added
* `LocalLLMHumanizerBackend` supporting local Ollama and `llama.cpp` endpoints with strict JSON schema enforcement and deterministic fallback.
* `Lean4SubprocessChecker` REPL/compiler hook with `lake env lean` integration and static `sorry`/`admit` detection.
* Expanded `Lean4ProofParser` and `RuleBasedHumanizerBackend` support for `calc` blocks, multi-branch `induction`/`cases` arms (`| case => ...`), `simp only [...]`, `suffices`, `by_contra`, `ext`, `funext`, and `congr`.
