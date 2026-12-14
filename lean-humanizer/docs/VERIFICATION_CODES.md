# Verification Error Codes

| Code | Trigger Condition | Automated Repair Action |
| :--- | :--- | :--- |
| `LEAN_KERNEL_REJECTED` | Live Lean check failed: non-zero exit, `declaration uses 'sorry'`, a non-standard axiom in `#print axioms`, or missing audit output. | Halts certification until valid Lean 4 proof is supplied. |
| `UNFINISHED_PROOF` | A step uses `sorry`/`admit` (static, always on). | None — source-level; loop halts. |
| `DUPLICATE_SEGMENT` | Same `step_id` narrated more than once. | Keeps one segment per step. |
| `FORWARD_REFERENCE` | A local is cited before the step that introduces it. | Regenerates segment. |
| `FALSE_CLAIM` | A formula stated in the prose is refuted by Lean in the step's context. | Correct or remove the formula. |
| `UNVERIFIED_CLAIM` (WARN; ERROR with `--claims strict`) | Lean can neither prove nor refute a stated formula at the step. | State only goals or direct consequences. |
| `UNGROUNDED_CITATION` | Prose invokes a named theorem/law/principle the step does not embody. | Cite only lemmas and tactics in the proof. |
| `UNRESOLVED_SYMBOL` (WARN, offline) | Unknown identifier and Lean unavailable, with `--offline-names warn`. | Run with Lean. |
| `STEP_UNALIGNED` (WARN) | Parser step has no matching Lean tactic position. | Parser limitation; goal states missing for that step. |
| `MISSING_STEP` | Ground-truth `step_id` omitted from `segments`. | Synthesizes missing segment at exact topological index. |
| `ORPHAN_SEGMENT` | Segment references non-existent `step_id`. | Drops ungrounded segment. |
| `ORDER_VIOLATION` | Segment order violates top-to-bottom tactic execution. | Re-indexes segments to `S1..Sn`. |
| `EMPTY_PROSE` | Prose shorter than 8 characters. | Regenerates full tactic prose. |
| `HALLUCINATED_SYMBOL` | `cited_symbols` or a `code` span in the prose names an identifier absent from the proof. | Strips invalid identifier and regenerates valid citations. |
| `UNMENTIONED_BINDER` | `introduced_symbols` item omitted from prose/citations. | Regenerates segment explicitly naming all binders. |
| `TACTIC_MISMATCH` | `segment.tactic != step.tactic`. | Re-binds segment to ground-truth tactic. |
| `UNGROUNDED_RHETORIC` | Forbidden hand-waving phrase detected. | Replaces with deterministic tactic justification. |
| `UNCLOSED_GOAL` | Final segment does not match terminal tactic `Sn`. | Restores terminal segment `Sn`. |
