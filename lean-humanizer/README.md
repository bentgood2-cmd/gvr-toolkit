# Lean Humanizer 0.5.4

Turns a Lean 4 tactic proof into a step-by-step English explanation, and checks that explanation against Lean
before certifying it. The loop is Generate → Verify → Repair (GVR): a narrator (rule-based, or a local LLM through
Ollama / llama.cpp) writes one paragraph per tactic step; the verifier checks every paragraph against the proof and
against Lean's own goal states; failed paragraphs are repaired and checked again.

## What the verifier checks
- **The proof itself.** Lean's kernel accepts it, with no `sorry` and only the axioms `propext`, `Classical.choice`
  and `Quot.sound`. The axiom list comes from Lean's environment (`collectAxioms`), not from parsing names.
- **An independent second kernel (0.5.1).** The proof's dependency closure is exported (`leanexport`) and re-checked
  by `nanoda_bin`, a separate type checker written in Rust. If the two kernels disagree, no certificate is issued.
- **Structure.** Every step is narrated once, in order. Every name the step binds is mentioned. No name is used
  before the step that introduces it.
- **Names.** Every identifier in the prose is in the proof, in Lean's printed goal states, or resolves in Lean's
  environment.
- **Formulas.** A formula the prose states is checked in place by Lean: it must be the goal, or provable from the
  context, and must not be refutable. A formula that is one relation or one numeral away from what Lean printed is
  rejected.
- **What each step does (0.5.0).**
  - "the goal becomes X": X must not be the goal from *before* the step.
  - "this closes the goal": Lean must show fewer goals after the step.
  - `h : T`: h must have type T. Checked textually, else with `guard_hyp`.
  - "backwards" / "right-to-left": must match the `←` arrows in the rewrite.
  - quoted tactic code (`wlog hx : 0 ≤ x`) must occur in the proof (0.5.3).
- **Method and cited results.** "By induction", "by contradiction", "by the X theorem": the step has to back the
  claim up.

## What it does not check
English with no formula, no name and no claim about the goal state. For example, "x is in xs" where the truth is
"x is in ys" passes. The certificate says this in its `narrative_verification` field.

## The oracle (0.5.1): a backup to check against
- `--snapshot-out snap.json` records every answer Lean gave the verifier: goal states, kernel and axiom audit,
  formula and hypothesis probes, name lookups, and the second kernel's verdict. The file is sealed by a SHA-256 hash,
  and that hash goes into the certificate. Snapshots are deterministic.
- `--replay snap.json --narrative-in result.json` re-verifies a narrative **without Lean installed**. A question the
  snapshot cannot answer fails the run (`ORACLE_INCOMPLETE`), so a replay never passes anything Lean was not asked.
  An edited snapshot is refused.
- `--drift-against snap.json` runs live and lists every answer that changed, for example after a Lean or Mathlib
  upgrade (exit code 2).

## Quickstart
```bash
# deterministic narrator, Lean kernel + second kernel + snapshot
PYTHONPATH=src python3 -m lean_humanizer.cli examples/add_comm_and_omega.lean --check-lean --snapshot-out snap.json --json > result.json
# re-check later, anywhere, without Lean
PYTHONPATH=src python3 -m lean_humanizer.cli examples/add_comm_and_omega.lean --replay snap.json --narrative-in result.json
# Mathlib proofs: point at a Lake project
PYTHONPATH=src python3 -m lean_humanizer.cli MyProof.lean --check-lean --lake-dir ~/mathlib4
# local LLM narrator
PYTHONPATH=src python3 -m lean_humanizer.cli MyProof.lean --check-lean --llm-endpoint http://127.0.0.1:11434/api/chat --llm-model qwen2.5-coder:7b
```
Requirements: Python ≥ 3.10; Lean 4 (tested with 4.36.0). For the second kernel you also need `leanexport` and
`nanoda_bin` on PATH or next to `lean`; without them it is skipped (`--second-kernel required` makes that an error).

## Documentation
[`docs/`](docs/README.md) covers:
- installation and the CLI ([USER_GUIDE](docs/USER_GUIDE.md));
- every finding code ([VERIFICATION_CODES](docs/VERIFICATION_CODES.md));
- the oracles ([ORACLE](docs/ORACLE.md));
- internals ([ARCHITECTURE](docs/ARCHITECTURE.md));
- the Python API ([API_REFERENCE](docs/API_REFERENCE.md));
- Lake, LLM and CI use ([INTEGRATION_GUIDE](docs/INTEGRATION_GUIDE.md));
- the evaluation protocol ([EVALUATION](docs/EVALUATION.md)).

The paper is `papers/lean-humanizer/lean-humanizer-paper.pdf` at the repository root.

## Tests
```bash
LEAN_BIN=$(which lean) python3 tests/test_gvr_suite.py      # and every tests/test_*.py
```
Each `test_v0XX.py` holds regressions for the defects fixed in that version; each one fails on the version before.

## Evidence
`stress_test/INDEX.md` has the results of every round. Each round was pre-registered and hashed, then run once,
on a held-out set of real Lean core and Mathlib theorems, against a frozen toolkit. Falsified predictions are
reported as falsified.

## Limits
- Tactic-mode proofs only (`:= by`). Term-mode proofs are refused.
- Honest-mode threat model for the first kernel. The second kernel re-checks the exported terms, but both
  kernels check what Lean's elaborator produced.
- The LLM narrations in Tiers A–H were written by Claude acting as the LLM. Tier Q measured the deployment model
  (qwen2.5-coder 7B, Q4_K_M) on 60 fresh Mathlib theorems:
  - its first answer was usable on 60/60 and certified as written on 21/60;
  - it fixed a flagged answer on 1 of 39 repairs;
  - the deterministic narrator took over on the other 38.

  Treat a 7B model as a draft writer whose output the verifier filters, not as a reliable repairer. The human
  faithfulness audit is still open (`stress_test/tier_q/REPORT_TIER_Q.md`).

## Licence
Copyright © 2026 Brett Goodwin. **All rights reserved.** See [LICENSE](LICENSE). The theorem files under
`stress_test/*/corpus_real/` and the population files are excerpts of Mathlib and of the Lean 4 core library,
used under the Apache License 2.0 (texts in [`third_party_licenses/`](third_party_licenses/)); see the
repository's THIRD_PARTY_NOTICES.md.
