# Architecture

```
                 ┌────────────────────────────── one Lean run (cached per source) ─────────────────────────┐
proof.lean ─▶ Parser ─▶ TheoremSpec ─▶ Extractor: kernel check + axiom audit + goals before/after each step ─┘
                              │
                              ▼
                   Narrator.generate_initial ──▶ segments ──▶ Verifier ──▶ report ──┬─ pass ─▶ Oracles ─▶ certificate
                              ▲                                   │ in-place probes  │
                              └──── Narrator.repair(findings) ◀───┴── (one Lean run) ─┘ fail (≤ max_repairs)
```

| Module | Role |
|---|---|
| `parser.py` | `Lean4ProofParser`: finds the declaration and splits its tactic block into `ProofStep`s, with binders and referenced names |
| `lean/lh_extract.lean` | Lean program: elaborates a file once and emits tactic goal states, messages and per-theorem axioms as JSON lines |
| `repl.py` | `Lean4SubprocessChecker`: runs Lean or the extractor, audits axioms, runs in-place probes, resolves names |
| `verifier.py` | `ProofAlignmentVerifier`: every check in [VERIFICATION_CODES.md](VERIFICATION_CODES.md) |
| `gvr.py` | `GenerateVerifyRepairEngine` (the loop and the certificate) and `RuleBasedHumanizerBackend` (the deterministic narrator) |
| `llm_backend.py` | `LocalLLMHumanizerBackend`: Ollama / OpenAI-compatible narrator with schema-constrained JSON and deterministic fallback |
| `oracle.py` | Second kernel, snapshot recorder and replayer, drift ([ORACLE.md](ORACLE.md)) |
| `cli.py` | Command-line front end |

## 1. Parsing

The parser is textual. It is not a Lean parser, and it is checked against Lean (§2).

- **Declaration.** The first `theorem` / `lemma` / `example`, or the one named by `--theorem`, including attributes and modifiers. The parser rejects term-mode proofs (`:=` without `by`, at bracket depth 0), so auto-param defaults such as `(h : i < n := by omega)` in a signature are not taken for a proof (0.4.7).
- **Steps.** The tactic block is grouped by column. A line belongs to the previous step while:
  - a bracket is still open;
  - the previous line ends with `:=`;
  - the line starts with `<;>`;
  - the line is indented deeper than the step.

  `| arm =>` alternatives, `case` / `next` blocks and bullets (`·`) open sub-steps with a `branch_label`. Alternatives that share the next right-hand side (`| [], _`) are not steps.
- **Binders.** Each step records the names it introduces:
  - `intro`, `rintro` / `rcases` / `obtain` patterns (`⟨x, hx⟩`, `h₁ | h₂`, `-`);
  - `have h :` and anonymous `have` (`this`);
  - `by_cases h :`, `set … with h`, `match h : e with`, `rename_i`, `fun` binders;
  - `induction … with | succ n ih` (arm binders bind once, on the arm's first step; the constructor tag is not a binder);
  - `suffices … by` / `from` tails, which are also scanned for referenced lemmas.
- **Referenced names** are the identifiers in the step's text. With the signature's names, they form the set of names the narration may cite.

## 2. The extractor: one Lean run for kernel, axioms and goal states

`lh_extract.lean` is modelled on leanprover-community/repl's InfoTree walk. It runs in a single process:

1. It elaborates the file with info trees enabled. All messages are emitted (errors decide acceptance).
2. It walks the info trees and, at each **requested** tactic position (the parsed steps' line and column), pretty-prints the goals before and after the tactic. Printing only at requested positions cut Mathlib outliers from 209 s to 1.7 s (0.4.8).
3. For every theorem declared in the file, it reads the axioms from the environment with `Lean.collectAxioms`.

`repl.py` compiles the extractor once per toolchain with `leanc -rdynamic` and caches the binary. A native run took 0.31 s against 1.53 s for `lean --run`. With `--lake-dir`, Lean runs as `lake env lean`, so Mathlib imports resolve.

**Acceptance rule.** The file passes only when all of these hold:
- there are no error messages;
- there is no `declaration uses 'sorry'`;
- every axiom of every declared theorem is in `{propext, Classical.choice, Quot.sound}`;
- every declared theorem has an axiom record (fail closed).

If the extractor cannot run, a plain `lean` run with appended `#print axioms` decides.

**Alignment.** Every tactic record is matched to a parsed step by its start position. A step with no matching record gets `STEP_UNALIGNED` (WARN) and no goal states. When several records start at the same position, the one with the widest span is used. A tactic whose syntax spans later steps (for example `induction … with | arms`) gets no after-state of its own.

## 3. In-place probes: one more Lean run for claims and names

The verifier collects every question it needs Lean to answer about the narration:
- formula claims;
- hypothesis descriptions;
- projections of locals to elaborate;
- unknown identifiers to look up.

All of them go into **one** probe run:

- **Formula probes** are inserted before the step and before the next step: `guard_target`, a supporting `have` and a refuting `have`. The exact tactics are in [VERIFICATION_CODES.md § How Lean decides a claim](VERIFICATION_CODES.md#how-lean-decides-a-claim).
- **Hypothesis probes:** `guard_hyp h : (T)`.
- **Term probes:** `have := (h.symm)` (each probe clears its own binding).
- **Name lookups:** `#check @Name`, placed after the proof body, inside the file's namespaces and `open`s.

Every probe is wrapped as `(first | (… ; trace "LH<kind><k>:ran") | skip)`. The rules for reading the results:

- **Never abort.** A failing probe cannot abort the tactic block, because `skip` always succeeds.
- **Positive evidence.** A result counts only if its trace appears as a whole output line. Linters that echo source text, which contains the trace string in quotes, cannot fake a run (0.4.9).
- **Logged errors.** Lean logs, rather than throws, failures inside a nested `by`. A `have` probe therefore also needs no error inside its own column span.
- **Parse errors.** Lean reports only the first parse error in a tactic block, and everything after it is skipped. A parse error is attributed to the probe whose text contains it. Unparseable probes are dropped and the run repeats, up to `max_probe_passes = 4`. A probe still unresolved after that gets no verdict (0.5.2).

The original proof is never changed. Probes go into a temporary copy, and the kernel verdict comes from the unmodified file (§2).

## 4. The verifier

`ProofAlignmentVerifier.verify(spec, segments)` runs the checks in a fixed order:
1. the unfinished-proof gate and the kernel result;
2. coverage, orphans, duplicates and order;
3. building the name universe: signature, binders, referenced names, Lean-printed names, dot-notation tails, locals;
4. one probe run for all claims, hypotheses, terms and names (§3);
5. per-segment checks: grounding, method, misquotes, claim verdicts, hypothesis types, rewrite direction, stale goals, closure, named results, binders, tactic field and rhetoric;
6. the terminal step, replay misses and step alignment.

Lean results are cached per source and per probe set. A repair round that does not change the questions asks Lean nothing new.

A report **passes** when it has no ERROR and coverage is 1.0.

## 5. The loop

`GenerateVerifyRepairEngine.run`:

1. Parse, then `prepare`: one extractor run attaches goal states to the steps.
2. `generate_initial` → verify. Trace row 0.
3. While the report fails and `iteration < max_repairs` (default 5):
   - stop at once if every error is source-level (`UNFINISHED_PROOF`, `LEAN_KERNEL_REJECTED`);
   - otherwise call `repair(spec, segments, report)` and verify again, adding one trace row per round.
4. Oracles, only if Lean verified the proof:
   - run the second kernel, or read its recorded verdict in a replay, and apply the withholding policy;
   - seal the snapshot if recording.
5. Certificate: SHA-256 over the payload listed in [USER_GUIDE.md § What a certificate means](USER_GUIDE.md#7-what-a-certificate-means).

### Narrators
- **`RuleBasedHumanizerBackend`.** A deterministic template per tactic family that names every binder and cited lemma. When goal states are available, it states the goal Lean printed after the step ("The goal becomes `…`"), or that the step closes the goal. Its `repair` re-renders every missing or flagged step and keeps the other segments, minus any cited symbol the step does not have. The output follows proof order, so orphans, duplicates and order violations disappear. It is the reference narrator for the false-reject measurements.
- **`LocalLLMHumanizerBackend`.** It sends the steps, with their goal states and the JSON schema, to a local model at temperature 0.1. On repair it also sends the previous segments and the findings (code, step, hint). The deterministic narrator takes over in three cases: the server is unreachable, it returns malformed JSON, or the model has used up `fallback_after` repair attempts (default 2). A model that keeps failing therefore cannot block convergence. `used_fallback` records when this happened.

## 6. Cost

Per engine run, the expensive operations are:
- one extractor run (kernel, axioms and goal states);
- at most one probe run per distinct question set, plus retries for parse errors;
- with the oracle, one compile + export + nanoda run.

Measured medians per C1 run on Mathlib:
- about 2.1–2.2 s without the second kernel (Tiers B–E);
- about 6.8–7.6 s with it (Tiers F–H, which ran with the default `--second-kernel optional`).

The second kernel's cost grows with the dependency closure; see [ORACLE.md § Cost](ORACLE.md#cost).
