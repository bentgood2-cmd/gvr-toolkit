# Evaluation

Seven rounds, each pre-registered before its code existed, frozen by SHA-256, and scored once on a fresh held-out set of
1,500 problems. All predictions with their observed values are in Appendix A of the paper; every verdict is computed from
the raw results by `papers/neuralese-translator/compute_results.py`.

**Headline.** <!-- HEADLINE:BEGIN -->
With the final verifier, 17,875 of 17,875 accepted glosses on four models were correct, every planted wrong gloss was rejected, and 0–0.47% of correct glosses were rejected. On a chain of three arbitrary random tables (M6), recursive interchange read every latent and translation reached 100% precision at 99.93% coverage. 43 of 45 pre-registered predictions held; the 2 falsified ones predicted gains over a perfect baseline.
<!-- HEADLINE:END -->

## Rounds

| Round | Pre-registration | Question | Models | Held-out set |
|---|---|---|---|---|
| A0 | `PREREG.md` | Does a GVR translator work on a readable latent model? | M1 | `heldout.json` |
| A1 | `PREREG_AMENDMENT_1.md` | Does it work when the logit lens reads at chance? | M2 (M1 regression) | `heldout2.json` |
| A2 | `PREREG_AMENDMENT_2.md` | Can it discover the vocabulary instead of being given it? | M3, M2 | `heldout3.json` |
| A3 | `PREREG_AMENDMENT_3.md` | Can it grow the vocabulary for a concept outside the grammar? | M4 (M2, M3 regression) | `heldout4.json` |
| A4 | `PREREG_AMENDMENT_4.md` | Can it name a concept that is arbitrary and used arbitrarily? | M5 (M4 regression) | `heldout5.json` |
| A5 | `PREREG_AMENDMENT_5.md` | Does transplant verification close the remaining soundness gaps? | M2–M5 | `heldout6.json` |
| A6 | `PREREG_AMENDMENT_6.md` | Can it read a chain of arbitrary steps? | M6 (M5 regression) | `heldout7.json` |

## Results by round

<!-- ROUNDS:BEGIN -->
| Round | Model | Coverage | Precision | Wrong glosses caught (random) | Correct glosses rejected | Predictions held |
|---|---|---|---|---|---|---|
| A0 | M1 | 100% (4,500/4,500) | 100% (4,500/4,500) | 98.64% | 0% | 7/9 |
| A1 | M2 | 98.75% (4,417/4,473) | 100% (4,417/4,417) | 100% | 1.25% | 6/6 |
| A2 | M3 | 98.98% (4,454/4,500) | 100% (4,454/4,454) | 100% | 1.02% | 6/6 |
| A3 | M4 | 98.5% (4,344/4,410) | 100% (4,344/4,344) | 100% | 1.47% | 6/6 |
| A4 | M5 | 97.55% (4,372/4,482) | 99.68% (4,358/4,372) | 98.55% | 2.45% | 6/6 |
| A5 | M2 | 99.82% (4,483/4,491) | 100% (4,483/4,483) | 100% | 0.18% | 5/5 |
| A5 | M3 | 100% (4,500/4,500) | 100% (4,500/4,500) | 100% | 0% |  |
| A5 | M4 | 99.53% (4,419/4,440) | 100% (4,419/4,419) | 100% | 0.47% |  |
| A5 | M5 | 99.93% (4,473/4,476) | 100% (4,473/4,473) | 100% | 0.07% |  |
| A6 | M6 | 99.93% (4,488/4,491) | 100% (4,488/4,488) | 100% | 0.07% | 7/7 |
<!-- ROUNDS:END -->

## Falsified predictions

P3 and P5 (round A0) predicted that verification would raise precision above the logit lens and that repair would raise
coverage. On M1 the lens was already 100% correct, so neither could happen. They stay falsified; round A1 built the model
(M2) on which repair is needed.

## Deviations

- **D1 (A1).** The pre-registered entropy-only obfuscation penalty left the true value as the lens's top reading; a rank term was added.
- **D2 (A1).** The penalty at weight 1.0 collapsed the model to chance; weight 0.3, ramped over 1,000 steps.
- **Dev-gold diagnosis (A4).** Dev-set gold labels were inspected to diagnose an extra symbol; the fix does not use gold.

Each was recorded in `DEVIATIONS.md` or the paper before the affected held-out run.

## Defects found in our own tooling

Fifteen, each fixed on dev data before the affected round's freeze. The two verifier soundness defects:

1. **False acceptance on unverifiable steps (A1).** Where a later "× 0" erases a step's value, substitution and intervention
   pass for any value; 74 of 74 glosses accepted on M2 dev by the no-repair path were wrong. Fix: informative
   alternatives only, abstain otherwise. Test: `harness/test_unidentifiable.py`.
2. **Item-level ambiguity for symbols (A4).** Two symbols with the same next-step value for a problem cannot be separated on
   that problem. Fixed by the transplant test (A5).

Two in discovery (unknown table cells; an unsupported extra symbol) and eleven in the harness. The full list is in §7 of
the paper.

## Threats to validity

Toy models (~0.8 M parameters); a single task family; exact ground truth; synthetic faults; one author; obfuscation
trained with gold; a shared development set across rounds; round 0's manifest reports two files changed by Amendment 1.
Details in §9 of the paper and in REPRODUCIBILITY.md.
