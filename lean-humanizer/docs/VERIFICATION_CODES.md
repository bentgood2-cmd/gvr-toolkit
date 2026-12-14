# Verification codes

Every finding has a `code`, a `severity` (`ERROR` or `WARN`), the `step_id` it concerns (or none, for whole-proof findings), a `message` and a `repair_hint`. The hint is what the repair prompt receives.

- A run **converges** when no ERROR remains and every step is covered. A WARN never blocks.
- **Source-level** codes (`UNFINISHED_PROOF`, `LEAN_KERNEL_REJECTED`) describe the Lean file itself. When these are the only errors left, the loop stops at once, because rewriting prose cannot fix a proof.
- **"Since"** is the first version with the check. Codes in the original 0.4.0 package are marked 0.4.0.
- **Evidence** gives the held-out detection rate of the matching mutation operator in Tier H (v0.5.3, 163 Mathlib theorems). A detection counts only if a new ERROR lands on the injected step; see [EVALUATION.md](EVALUATION.md). Operator rates are not per-code rates: the new error may carry a different code.

The checks fall into four groups:

| Group | Codes | Needs Lean? |
|---|---|---|
| A. Proof and oracle | `UNFINISHED_PROOF`, `LEAN_KERNEL_REJECTED`, `SECOND_KERNEL_REJECTED`, `SECOND_KERNEL_INCOMPLETE`, `SECOND_KERNEL_UNAVAILABLE`, `ORACLE_INCOMPLETE`, `STEP_UNALIGNED` | yes, except `UNFINISHED_PROOF` |
| B. Structure | `MISSING_STEP`, `ORPHAN_SEGMENT`, `DUPLICATE_SEGMENT`, `ORDER_VIOLATION`, `EMPTY_PROSE`, `TACTIC_MISMATCH`, `UNCLOSED_GOAL` | no |
| C. Grounding | `HALLUCINATED_SYMBOL`, `UNRESOLVED_SYMBOL`, `FORWARD_REFERENCE`, `UNMENTIONED_BINDER`, `MISQUOTED_CODE`, `UNGROUNDED_CITATION`, `METHOD_MISMATCH`, `UNGROUNDED_RHETORIC` | for name resolution only |
| D. Lean-decided content | `FALSE_CLAIM`, `UNVERIFIED_CLAIM`, `MISSTATED_FORMULA`, `STALE_GOAL`, `CLOSURE_MISMATCH`, `HYP_MISDESCRIBED`, `DIRECTION_MISMATCH` | yes |

---

## A. Proof and oracle

### `UNFINISHED_PROOF` — ERROR, source-level, since 0.4.1
**Trigger.** A step's text contains `sorry` or `admit` as a token (comments and identifiers such as `sorry_free` are ignored).
**Decided by.** A static scan. It always runs, with or without Lean. Without it, a `sorry` proof used to converge when Lean was off.

### `LEAN_KERNEL_REJECTED` — ERROR, source-level, since 0.4.0
**Trigger.** The Lean check of the whole file did not pass. The message carries Lean's diagnostics, which include:
- an elaboration or kernel error (exit code non-zero);
- `declaration uses 'sorry'` (`UNFINISHED_PROOF_SORRY`);
- an axiom outside `propext`, `Classical.choice`, `Quot.sound` (`NONSTANDARD_AXIOM:<name>`), which covers `sorryAx`, user `axiom`s and the auxiliary axiom of `native_decide`;
- theorems declared but no axiom record returned (`AXIOM_AUDIT_MISSING`, fail closed);
- the analysis exceeded its timeout (`LEAN_TIMEOUT`);
- no Lean binary under `--strict-lean` (`LEAN_BINARY_MISSING`).

**Decided by.** One Lean run of the bundled extractor. It elaborates the file, then reads each theorem's axioms from Lean's environment with `Lean.collectAxioms` (the function behind `#print axioms`). If the extractor cannot run, a plain `lean` run plus an appended `#print axioms` (printed with `pp.fullNames`) decides.
**Limits.** An honest-mode check. Malicious meta-code can change what the elaborator reports; the second kernel narrows this, but see [ORACLE.md § Threat model](ORACLE.md#threat-model).

### `SECOND_KERNEL_REJECTED` / `SECOND_KERNEL_INCOMPLETE` / `SECOND_KERNEL_UNAVAILABLE` — ERROR, since 0.5.1
**Trigger.** Lean accepted the proof, and then the independent kernel (`leanexport` → `nanoda_bin`):
- rejected it (`REJECTED`);
- could not complete: the compile or export failed, the export lacks a target theorem, the checker reported 0 declarations, or the run timed out after 900 s (`INCOMPLETE`);
- was not installed while `--second-kernel required` (`UNAVAILABLE`).

**Effect.** The certificate is withheld: `kernel_verified` becomes false and the run does not converge. With `--second-kernel optional` (default), missing tools are recorded as `unavailable` and do not block. See [ORACLE.md](ORACLE.md).
**Evidence.** Tiers F–H: the second kernel accepted 487/487 proofs Lean accepted. Tier F: a proof made to use a custom axiom was withheld 162/162, and invalid swapped proof terms were rejected 149/149.

### `ORACLE_INCOMPLETE` — ERROR, since 0.5.1
**Trigger.** In a replay (`--replay`), the verifier asked a question the snapshot cannot answer: an unknown source, a goal-state query at other positions, a formula probe, or a name lookup that was never recorded.
**Why an error.** A replay must never pass something live Lean was not asked. Tier F: 0 unsound passes in 1,122 mutated narrations [0, 0.3%].

### `STEP_UNALIGNED` — WARN, since 0.4.4
**Trigger.** Lean ran and returned tactic positions, but none starts where the parser put a step. (Hole alternatives such as `| cons a t ih => ?_` are exempt.)
**Effect.** That step has no goal states, so the checks in group D that need them (`STALE_GOAL`, `CLOSURE_MISMATCH`, part of `HYP_MISDESCRIBED`) skip it. It is a parser self-check: report the proof if you see it.
**Evidence.** Tier B: 1 of 223 theorems had one.

---

## B. Structure

These checks compare the list of segments with the list of parsed tactic steps.

| Code | Since | Trigger |
|---|---|---|
| `MISSING_STEP` | 0.4.0 | A step has no segment |
| `ORPHAN_SEGMENT` | 0.4.0 | A segment's `step_id` matches no step |
| `DUPLICATE_SEGMENT` | 0.4.1 | A step is narrated more than once (before 0.4.1 this passed with 100 % coverage) |
| `ORDER_VIOLATION` | 0.4.0 | Segments are out of the proof's top-to-bottom order |
| `EMPTY_PROSE` | 0.4.0 | A segment has fewer than 8 non-blank characters |
| `TACTIC_MISMATCH` | 0.4.0 | The segment's `tactic` field differs from the step's tactic |
| `UNCLOSED_GOAL` | 0.4.0 | The proof's last step is terminal but the last segment is not that step |

**Evidence (Tier H).** Dropping the last step (M5) 105/105; swapping two adjacent steps (M6) 105/105; duplicating a step (M7) 163/163.

---

## C. Grounding

### `HALLUCINATED_SYMBOL` — ERROR, since 0.4.0 (extended in 0.4.1, 0.4.5, 0.5.2)
**Trigger.** The prose names a Lean identifier that does not exist here. Three sources of names are checked:
1. `cited_symbols` of the segment that are not in the theorem's signature, any step's introduced or referenced names, or a prefix of one (`BitVec.not_lt` for `BitVec.not_lt.mp`);
2. identifiers inside code spans;
3. Lean-looking identifiers in plain text: `Namespace.name` with a capitalised namespace, or `snake_case`.

**Decided by.** A name is accepted if any of these holds:
- it occurs in the proof text, the signature or Lean's printed goal states;
- it is the lemma a dot-notation call in the proof resolves to (`f_cont.exists_contMDiff_approx_and_eqOn`);
- it is a projection of a local (`h.symm`, `l₁.length`) that elaborates as a term at the step;
- `#check @name` succeeds after the proof, inside the file's namespaces and `open`s.

Without Lean, every unknown name is an error, unless `--offline-names warn` makes it `UNRESOLVED_SYMBOL`.
**Evidence (Tier H).** Lemma renamed in a code span (M2): 142/142.

### `UNRESOLVED_SYMBOL` — WARN, since 0.4.4
**Trigger.** As `HALLUCINATED_SYMBOL`, but Lean was unavailable to resolve the name and `--offline-names warn` was given.

### `FORWARD_REFERENCE` — ERROR, since 0.4.1
**Trigger.** A segment cites a symbol that is introduced by a later step. Signature names, and names that occur in the step's own text, are exempt.

### `UNMENTIONED_BINDER` — ERROR, since 0.4.0
**Trigger.** A step introduces a name (`intro x hx`, `obtain ⟨y, hy⟩`, an arm `| succ n ih =>`, `have h :`, `rename_i`, `fun` binders, …) and the segment does not mention it as a whole identifier. ("h" inside "the" does not count; that was a 0.4.0 bug.)
**Why.** A reader who meets `ih` two steps later needs to know where it came from.
**Evidence (Tier H).** Introduced names replaced by "it" (M4): 63/63.
**Limits.** The rule is strict. In Tier H it fired on one honest narration that never named an arm binder `n` it did not need.

### `MISQUOTED_CODE` — ERROR, since 0.4.5 (extended in 0.5.3)
**Trigger.** A code span that starts with a tactic name (a fixed list of 91, or the step's own tactic) does not occur, whitespace-normalised, in the proof text or in Lean's printed goals.
**Example.** Quoting `wlog hx : 1 ≤ x` when the proof says `wlog hx : 0 ≤ x`.

### `UNGROUNDED_CITATION` — ERROR, since 0.4.4
**Trigger.** The prose invokes a named result: "the … theorem / lemma / law / principle / property / inequality / axiom / conjecture", "X's … theorem", or "theorem of X". It is an error when:
- the phrase contains a proper name (a capitalised word) that occurs nowhere in the proof, as in "by the Cauchy–Schwarz inequality" in a proof that never uses it; or
- it names one of 11 known principles without the matching evidence in the step or its arm's opening tactic. The principles and their evidence are: excluded middle (`by_cases`, `Classical`, `em`, `by_contra`, `Decidable`), transitivity, De Morgan, distributivity, commutativity, associativity, cancellation, extensionality, reflexivity, symmetry and induction. Each has its own tactics and lemma patterns (see `_GROUNDED_PRINCIPLES` in `verifier.py`).

**Exempt.** A phrase directly followed by a code span or by a name from the proof ("the lemma `Nat.add_succ`", "the helper lemma h3"), and phrases with a possessive ("its …", "this …").
**Evidence (Tier H).** "By the Cauchy–Schwarz inequality, " prepended (M3): 163/163.

### `METHOD_MISMATCH` — ERROR, since 0.4.2
**Trigger.** The prose commits to a proof method the step does not use:

| Prose says | Accepted if the step (or its arm's opener) contains |
|---|---|
| "induction" | `induction`, `induction'`, `.rec`, `.strong…` |
| "contradiction", "absurd" | `by_contra`, `contradiction`, `absurd`, `exfalso`, `False.elim`, `.elim`, `omega`, `simp…`; or the goal before the step is `False` |
| "commutativity" | `…comm…`, `ring`, `omega`, `simp…`, `ac_rfl` |
| "case split", "case analysis" | `cases`, `rcases`, `by_cases`, `obtain`, `match`, `split`, `induction` |
| "left disjunct" / "right disjunct" | not contradicted by `Or.inr` / `Or.inl` |

**Evidence (Tier H).** "By induction on the structure, " prepended to a closing automation step (M8): 76/76.

### `UNGROUNDED_RHETORIC` — ERROR, since 0.4.0
**Trigger.** One of eight phrases: "clearly obvious", "by magic", "intuitively trivial", "without loss of generality" (allowed when the proof uses `wlog`), "it is easy to see", "obviously", "left as an exercise", "trivially true".

---

## D. Lean-decided content

These checks need Lean's goal states, in-place probes, or both. They are what separates this verifier from a structural checker.

### How formula claims are found
A formula claim is any of:
- a code span containing a relation (`=`, `≠`, `≤`, `<`, `≥`, `>`, `↔`, `∧`, `∨`, `¬`, `∣`) that is not quoted tactic code, not a definition (`:=`, `=>`), and not a functional operator (`<$>`, `>>=`, `<|>`, …). For `h : P`, the claim is `P`;
- "`X` is `Y`" or "`X` equals `Y`", read as `(X) = (Y)`;
- a formula in plain text, grown outward from a relation symbol over numerals, operators and names of this theorem, so English words end it ("so n + 1 ≤ m holds").

### How Lean decides a claim
1. **Already printed.** A claim that is literally (up to whitespace and outer brackets) a hypothesis type or goal Lean printed before or after the step is `supported` with no probe.
2. **In-place probes.** Otherwise the claim is inserted into a copy of the file just before the step, and again just before the next step. Three probes run there:
   - `guard_target = (P)` — it is the goal;
   - `have : (P) := by first | (assumption; done) | (rfl; done) | (decide; done) | (omega; done) | (simp_all; done)` — it follows from the context;
   - `have : ¬ (P) := by first | (decide; done) | (omega; done) | (simp_all; done)` — it is refuted.

   Each probe is wrapped in `first | … | skip` and prints a trace token only when it ran. A probe counts only on that positive evidence, and only if no error was logged inside its own text span. (Before 0.4.9, Mathlib's linters echoed the probe source, and the echo was read as a trace; this was a soundness bug, found on Tier C.) All probes for all segments share one Lean run. Probes that fail to parse are dropped and the rest re-run, up to 4 passes.
3. **Verdict.**
   - `supported`: the goal or fact probe succeeded, or the context proves both P and ¬P (vacuous) and the claim is not a near miss;
   - `misstated`: not supported, and one relation or numeral away from something Lean printed;
   - `refuted`: only the refutation probe succeeded;
   - `open`: probes ran and none of the above.

   A claim containing Lean's elision `⋯` cannot be re-parsed: it is `misstated` if it is a near miss, else `open`.

### `FALSE_CLAIM` — ERROR, since 0.4.4
**Trigger.** Verdict `refuted`: Lean proved the negation of the stated formula at the step.

### `UNVERIFIED_CLAIM` — WARN (ERROR with `--claims strict`), since 0.4.4
**Trigger.** Verdict `open`. True claims that need more than the fixed tactic set land here, so the default is a warning.

### `MISSTATED_FORMULA` — ERROR, since 0.4.8
**Trigger.** Verdict `misstated`. The stated formula has the same tokens as a hypothesis type or goal Lean printed around the step, except for exactly one changed numeral or one flipped relation (`=`/`≠`, `≤`/`>`, `<`/`≥`, `≤`/`<`, `≥`/`>`, `∧`/`∨`, `↔`/`→`), and Lean does not support it.
**Why.** It catches misquotes of goals Lean prints with elided proof terms, which cannot be probed. A context where Lean proves everything does not excuse a misquote.
**Evidence (Tier H).** First numeral +1 or first relation flipped in a stated formula (M1), across `FALSE_CLAIM` / `MISSTATED_FORMULA` / strict `UNVERIFIED_CLAIM`: 64/66 as errors.

### `STALE_GOAL` — ERROR, since 0.5.0
**Trigger.** A code span placed right after "becomes", "into", "leaving", "leaves", "left with", "now", "to get", "reduces to", "giving", "turning it into" (and similar) gives, as the step's result, a goal Lean shows *before* the step. It must also not appear in the state after the step as a goal or hypothesis type. Needs both goal states.
**Evidence (Tier H).** Result replaced by the pre-step goal (M9): 74/74.

### `CLOSURE_MISMATCH` — ERROR, since 0.5.0
**Trigger.** The prose says the step closes, finishes, completes, discharges or settles the goal or proof, but Lean shows at least as many goals after the step as before.
**Evidence (Tier H).** "This closes the current goal." on steps that close none (M10): 103/103.

### `HYP_MISDESCRIBED` — ERROR, since 0.5.0 (repaired in 0.5.2 and 0.5.4)
**Trigger.** The prose describes a local with a type (`` `h : T` ``, `h : T` in plain text, "h states / says / asserts T"), and the type is not Lean's type for `h`.
**Decided by.**
1. A textual match against the type Lean printed for `h` passes. For a name the step introduces, only the state after the step counts (it may shadow an older `h`). For other names, the states before and after the step count, but the next step's state is used only if it continues the same goal (since 0.5.4; before that, an arm binder could be judged in a sibling branch).
2. Otherwise `guard_hyp h : T` runs in place: it passes up to reducible definitional equality.
3. If Lean cannot read `T`, there is no verdict, unless `T` is exactly the printed type of a different hypothesis in the same context, which is an error.

Unquoted text with words that are not Lean names in this proof ("n < 3 holds trivially") is not judged. `x : T := v` is judged as `x : T`.
**Evidence (Tier H).** "Here h : `T'`." with another hypothesis's type (M11): 58/58.

### `DIRECTION_MISMATCH` — ERROR, since 0.5.0
**Trigger.** On a rewrite step (`rw`, `rewrite`, `erw`, `rwa`, `nth_rewrite`, `nth_rw`, `simp_rw`):
- the prose says "backwards", "right-to-left", "in reverse", "reversed" or "back into/to", and no rewrite (among those the prose names, else all) uses `←`; or
- it says "forwards" or "left-to-right", and every such rewrite uses `←`.

---

## Not a finding: `ORACLE_DRIFT`
`--drift-against` prints `ORACLE_DRIFT: <what changed>` lines and exits 2. They compare two snapshots and do not affect convergence. See [ORACLE.md § Drift](ORACLE.md#4-drift).

## Known blind spots
- **Errors stated only in words.** "This works because f is monotone" is not checked, whatever f is. Tiers G–H: 0/9 caught.
- **True but irrelevant formulas.** A formula that holds at the step passes, even if the proof does not use it ([USER_GUIDE.md § 6](USER_GUIDE.md#6-example-what-a-faulty-narration-produces)).
- **Claims needing real proof search.** They become `UNVERIFIED_CLAIM` (a warning by default).
- **Steps without goal states** (`STEP_UNALIGNED`) skip the after-state checks.
