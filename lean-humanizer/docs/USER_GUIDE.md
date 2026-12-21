# User guide

## 1. Requirements

| Component | Needed for | Tested version |
|---|---|---|
| Python ≥ 3.10 | everything | 3.11 |
| Lean 4 (`lean`, `leanc`) | `--check-lean`: goal states, formula probes, kernel check, axiom audit | 4.36.0 |
| Lake + a built project | proofs that import Mathlib or other packages | Lake 4.36.0, Mathlib v4.36.0 (commit `fc4f59e`) |
| `leanexport` (lean4export) and `nanoda_bin` | the independent second kernel | lean4export 3.1.0, nanoda_bin 0.4.17 |
| A local LLM server (Ollama or llama.cpp) | LLM narration (optional) | Ollama v0.40.25's llama-server with qwen2.5-coder 7B Q4_K_M (Tier Q) |

The package has no Python dependencies. Without Lean it still runs, but only the structural and grounding checks apply.

## 2. Install

```bash
pip install ./lean-humanizer        # installs the `lean-humanizer` command
# or, without installing:
PYTHONPATH=lean-humanizer/src python -m lean_humanizer.cli proof.lean
```

On the first live run, the bundled goal-state extractor (`lean/lh_extract.lean`) is compiled to a native binary with the toolchain's `leanc` and cached under `$XDG_CACHE_HOME/lean_humanizer/` (default `~/.cache/lean_humanizer/`), one build per Lean version. If `leanc` is missing or the build fails, the extractor runs with `lean --run` instead (about 5× slower). If the extractor cannot run at all, a plain `lean` check decides acceptance, and no goal states are available.

## 3. First run

`examples/add_comm_and_omega.lean`:

```lean
theorem calc_and_bound (n m : Nat) (h : n = m) : n + 0 ≤ m + 1 := by
  simp only [Nat.add_zero]
  calc
    n = m := h
    _ ≤ m + 1 := by omega
```

```console
$ lean-humanizer examples/add_comm_and_omega.lean --check-lean
Theorem `calc_and_bound`: n + 0 ≤ m + 1
1. [S1] Apply restricted simplification (`simp`) using Nat.add_zero (`simp only [Nat.add_zero]`). The goal becomes `n ≤ m + 1`.
2. [S2] Establish a transitive chain of equalities/inequalities via `calc n = m := h _ ≤ m + 1 := by omega`. This closes the current goal.

[GVR] converged=True iterations=0 sha256=f07ce0f561ac3eff
[Lean] verified axioms=['Quot.sound', 'propext']
[Claims] {'supported': 1, 'refuted': 0, 'open': 0, 'misstated': 0}
[Second kernel] accepted (nanoda_bin 0.4.17, 1418 declarations)
[Oracle] snapshot b6b2e2bab302bf85
```

How to read it:

- **Narrative.** One numbered segment per tactic step (`S1`, `S2`, …). "The goal becomes `n ≤ m + 1`" is the goal Lean printed after `simp only`, not a guess.
- **`[GVR]`.** `converged=True` means no ERROR finding remained. `iterations` counts repair rounds (0 means the first draft passed). `sha256` is the start of the certificate hash.
- **`[Lean]`.** `verified` means Lean elaborated the file with no error, no `sorry`, and only the three standard axioms (`propext`, `Classical.choice`, `Quot.sound`). The other values are `REJECTED …`, `SKIPPED (no Lean binary; proof NOT kernel-checked)`, and `not-run`.
- **`[Claims]`.** Verdicts on the formulas the prose states: `supported` (Lean confirmed it in place), `refuted`, `open` (Lean could neither prove nor refute it), and `misstated` (one relation or numeral away from what Lean printed).
- **`[Second kernel]`.** The independent re-check; see [ORACLE.md](ORACLE.md).
- **`[Oracle]`.** The hash of the snapshot of every answer Lean gave in this run.
- Findings, if any, follow as `CODE step: message`.

## 4. Command-line reference

```
lean-humanizer INPUT.lean [options]
```

| Option | Default | Effect |
|---|---|---|
| `--theorem NAME` | first declaration | Which `theorem` / `lemma` / `example` in the file to narrate |
| `--max-repairs N` | 5 | Maximum repair rounds. Forced to 0 with `--narrative-in` or `--replay` |
| `--json` | off | Print the full result (narrative, segments, findings, trace, certificate, second-kernel record) as JSON |
| `--check-lean` | off | Run Lean: goal states, kernel check, axiom audit, formula/hypothesis probes, name resolution |
| `--strict-lean` | off | As `--check-lean`, and exit 1 unless the proof was kernel-verified. A missing Lean binary rejects (`LEAN_BINARY_MISSING`) instead of `SKIPPED` |
| `--lake-dir DIR` | none | Run Lean as `lake env lean` inside the Lake project `DIR` (needed for `import Mathlib`) |
| `--llm-endpoint URL` | none | Narrate with a local LLM at this chat endpoint instead of the deterministic narrator |
| `--llm-model TAG` | `qwen2.5-coder:7b` | Model tag sent to the endpoint |
| `--llm-style ollama\|openai` | `ollama` | Payload format: Ollama `/api/chat` or OpenAI-compatible `/v1/chat/completions` (llama.cpp) |
| `--claims warn\|strict` | `warn` | A formula Lean can neither prove nor refute (`UNVERIFIED_CLAIM`) is a warning, or a blocking error |
| `--offline-names error\|warn` | `error` | Without Lean, an identifier in the prose that the proof does not use is an error, or a warning (`UNRESOLVED_SYMBOL`) |
| `--second-kernel off\|optional\|required` | `optional` | Re-check accepted proofs with `leanexport` + `nanoda_bin`. `optional`: skipped if the tools are missing. `required`: missing tools withhold the certificate |
| `--snapshot-out FILE` | none | Run live and write the sealed oracle snapshot (implies a live run) |
| `--replay FILE` | none | Answer every Lean query from a snapshot instead of running Lean |
| `--narrative-in FILE` | none | Verify the `segments` of an earlier `--json` result instead of generating a narrative |
| `--drift-against FILE` | none | Run live and list every answer that differs from a stored snapshot (implies a live run) |

### Exit codes

| Code | Meaning |
|---|---|
| 0 | Converged (no ERROR finding), and kernel-verified if `--strict-lean` was given |
| 1 | Not converged, or `--strict-lean` without a kernel-verified proof |
| 2 | `--drift-against` found at least one changed answer (takes precedence over 0 and 1) |

A Python exception (for example, a term-mode proof the parser refuses, or a snapshot whose hash does not match its content) exits non-zero with a traceback.

## 5. Common tasks

**Mathlib proofs.** Build the Lake project once (`lake exe cache get && lake build`), then:

```bash
lean-humanizer MyProof.lean --check-lean --lake-dir ~/mathlib4
```

The file is checked with the project's environment, so its `import` lines must resolve there. The default Lean timeout is 30 s per launch. Through the Python API it is `Lean4SubprocessChecker(timeout_sec=…)`; the CLI does not expose it.

**Check a narration someone else wrote.** Put it in the `segments` format (see [API_REFERENCE.md § HumanizedSegment](API_REFERENCE.md#humanizedsegment)) inside a JSON object, then:

```bash
lean-humanizer proof.lean --check-lean --narrative-in narration.json
```

No repair is attempted; the findings say what is wrong.

**Archive a verdict and re-check it later without Lean.**

```bash
lean-humanizer proof.lean --check-lean --json --snapshot-out snap.json > result.json
# later, on any machine, no Lean installed:
lean-humanizer proof.lean --replay snap.json --narrative-in result.json
```

The replay reproduces the live verdict. If the narration was edited and needs a Lean answer the snapshot lacks, the run fails with `ORACLE_INCOMPLETE` instead of passing. See [ORACLE.md](ORACLE.md).

**Detect behaviour changes after a Lean or Mathlib upgrade.**

```bash
lean-humanizer proof.lean --lake-dir ~/mathlib4 --narrative-in result.json --drift-against snap.json
echo $?   # 2 if any goal state, axiom set, probe or name answer changed
```

## 6. Example: what a faulty narration produces

The same proof, with an edited narration:

```console
$ lean-humanizer examples/add_comm_and_omega.lean --check-lean --narrative-in bad.json
Theorem `calc_and_bound`: n + 0 ≤ m + 1
1. [S1] Simplify with `Nat.add_zero`; the goal becomes `n + 0 ≤ m + 1`.
2. [S2] Chain `n = m` (by h) with `m ≤ m + 2`, which closes the goal.

[GVR] converged=False iterations=0 sha256=970058ea5072a546
[Lean] verified axioms=['Quot.sound', 'propext']
[Claims] {'supported': 3, 'refuted': 0, 'open': 0, 'misstated': 0}
[Second kernel] accepted (nanoda_bin 0.4.17, 1418 declarations)
[Oracle] snapshot ee76f082fc4fe2e0
  STALE_GOAL S1: The prose gives `n + 0 ≤ m + 1` as the result of S1, but that is the goal before the step.
```

S1 is caught: the prose reports the goal from *before* `simp only` as its result. S2 is not caught, and this is a real limit. `m ≤ m + 2` is true in that context, so Lean supports it, even though the proof's `calc` goes through `m + 1`. The verifier checks that stated formulas hold at the step; it does not check that they are the ones the proof uses.

Replaying the same faulty narration against the snapshot of the honest run adds `ORACLE_INCOMPLETE`, because Lean was never asked about `m ≤ m + 2`:

```console
$ lean-humanizer examples/add_comm_and_omega.lean --replay snap.json --narrative-in bad.json
...
  STALE_GOAL S1: The prose gives `n + 0 ≤ m + 1` as the result of S1, but that is the goal before the step.
  ORACLE_INCOMPLETE : The oracle snapshot could not answer 1 Lean query (e.g. probe:m ≤ m + 2).
```

## 7. What a certificate means

The certificate hash covers: toolkit version, theorem name, source hash, convergence, repair count, coverage, the narrative, the scope statement below, the claim verdict counts, the second-kernel verdict, the snapshot hash, whether the run was a replay, and the kernel record (executed, passed, axioms).

`converged=True` with `[Lean] verified` means all of the following:

1. Lean elaborated the file without errors, without `sorry`, and with no axiom outside `propext`, `Classical.choice` and `Quot.sound`. With the second kernel on and available, `nanoda_bin` also accepted the exported proof.
2. Every tactic step has exactly one segment, in proof order, naming the binders the step introduces.
3. Every Lean identifier the prose names (in a code span, or written Lean-style in plain text, such as `Nat.succ_le` or `add_comm`) exists in the proof, in Lean's printed goal states, or in Lean's environment. Projections of locals (`h.symm`) elaborate in context.
4. Every formula the prose states held at that step: it was literally printed by Lean, it was the goal, or Lean proved it from the context with a small fixed tactic set. A formula one relation or numeral away from what Lean printed fails unless Lean proves it (a true weaker restatement such as `a ≤ b` from `a < b` passes).
5. "The goal becomes `X`" did not give the pre-step goal; "this closes the goal" was said only of a step that closes one; `h : T` matched Lean's type for `h`; a stated rewrite direction matched the `←` arrows.
6. Proof methods ("by induction", "by contradiction") and named results ("by the triangle inequality") are backed by the step's tactic or lemmas, and no forbidden hand-waving phrase ("obviously") appears.

It does **not** mean:

- that the explanation is complete, well chosen, or helpful to a reader;
- that a formula the prose states is the one the proof uses (§6, S2);
- that claims made only in words are true. Tiers G–H caught 0 of 9 planted errors of this kind;
- that the proof is safe against adversarial meta-programs. The kernel check is an honest-mode check (see [ORACLE.md § Threat model](ORACLE.md#threat-model)).

The certificate carries the scope string `narrative_verification`, which says this in one line:
`structural+grounding+method-claims+named-results+formula-claims(Lean-probed)+after-state/closure/hypothesis-type/rewrite-direction claims(Lean goal states); other free-text semantics unverified`.

## 8. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `ValueError: Only tactic-mode proofs (:= by) are supported` | Term-mode proofs are refused by design. Narrate a tactic proof. |
| `[Lean] SKIPPED (no Lean binary …)` | `lean` is not on PATH. Add the toolchain's `bin/` to PATH, or use `--strict-lean` to make this an error. |
| `LEAN_KERNEL_REJECTED … unknown module prefix` | The file imports a package; pass `--lake-dir` to a built project that contains it. |
| `LEAN_KERNEL_REJECTED … LEAN_TIMEOUT` | Analysis exceeded 30 s. Use the Python API with a larger `timeout_sec`. |
| `LEAN_KERNEL_REJECTED … NONSTANDARD_AXIOM:…` | The proof depends on an axiom outside the standard three: `sorryAx`, a custom `axiom`, or the auxiliary axiom `native_decide` creates. |
| `STEP_UNALIGNED` warnings | The parser and Lean disagree about where a step starts; that step has no goal states, so the semantic checks skip it. Please report the proof. |
| `SECOND_KERNEL_INCOMPLETE` | The export lacked a target theorem, the checker reported 0 declarations, or it timed out (900 s). The certificate is withheld. |
| `SECOND_KERNEL_UNAVAILABLE` | `--second-kernel required` and `leanexport` / `nanoda_bin` were not found next to `lean` or on PATH. |
| `ValueError: oracle snapshot hash does not match its content` | The snapshot was edited or corrupted. Replays refuse it by design. |
