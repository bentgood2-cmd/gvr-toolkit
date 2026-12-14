# Pre-registration — Tier Q: the deployment LLM and a human audit (toolkit v0.5.4)

This is the last tier: the one thing the earlier tiers could not measure. The Claude workspace has no GPU and
cannot reach the model registries, so this runs in Colab (`lean_humanizer_tierQ_qwen.ipynb`) on a GPU runtime.
The corpus below was sampled and hashed in the Claude workspace before the model ever saw it.

## System under test
lean-humanizer v0.5.4 (frozen, MANIFEST_Q_toolkit.sha256), Lean 4.36.0, Mathlib v4.36.0,
narrator = qwen2.5-coder:7b through Ollama (`/api/chat`, JSON-schema-constrained output, temperature 0.1), the GVR loop with its default settings
(up to 5 repairs; after 2 failed model repairs it falls back to the rule-based narrator).
The second kernel is off, for speed; it was measured in Tiers F–H.
v0.5.4 = v0.5.3 + two fixes from Tier H (now development data): a binder bound by an induction/cases arm was
judged in the next step's context, which can be another branch (Tier H's one rejected honest narration); and
terms continued on a later line were split into bogus steps. In Tier H, v0.5.3 held 5 of 6 predictions. The
v0.5.4 fixes have no held-out test other than this tier.

## Corpus
The Tier C population minus every file sampled in Tiers B–H. Seed = int(sha256(PREREG_Q.md)[:8],16).
60 theorems with 1–8 parsed steps, seeded round-robin over families, compiled with `lake env lean`.

## Measures
- Per theorem:
  - whether the model's first answer is usable (valid JSON, right steps);
  - whether the verifier accepts it as is;
  - whether the loop certifies a narration written by the model itself (no fallback);
  - whether it certifies one only after falling back to the rule-based narrator;
  - time and number of model calls.
- Human audit. Each step of the model's first narration, and of its certified final narration, goes into
  `audit_blind.csv`, shuffled, with the Lean step and the goal before it. The verifier's verdict and the
  condition are hidden. Two people who read Lean label each item faithful (Y) or not (N), independently.

## Predictions
P-Q1 No engine crash; an unusable model answer always falls back safely (0 crashes / 60).
P-Q2 The loop certifies the model's own text on ≥ 50% of theorems.
P-Q3 ≥ 90% of steps in certified narrations are judged faithful (items both raters agree on).
P-Q4 ≥ 60% of first-answer steps that the verifier flagged with an ERROR are judged unfaithful.
P-Q5 (reported, no threshold) the share of first-answer steps the verifier passed that are judged
     unfaithful (the verifier's misses), and Cohen's kappa between the raters.

## Threats (stated in advance)
- I wrote the verifier and this protocol. The raters are whoever the user recruits; they see the Lean step and
  goal state, but not the verifier's output.
- Two raters, about 60 theorems: the intervals will be wide.
- One model at one temperature; the results say nothing about other models.
