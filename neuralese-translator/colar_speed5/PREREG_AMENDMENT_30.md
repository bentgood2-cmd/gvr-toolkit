# Amendment 30 — Compression as a stress: CoLaR at thinking speed 5

Written 2026-12-25 UTC after Amendment 29, before CoLaR at speed 5 has been run on any problem in `splits_a30.json`'s held-out list.

## Question
CoLaR's prompt sets how many reasoning tokens each thought compresses ("Thinking speed: 1–5"). A28 used speed 2. At speed 5 each
thought packs about five tokens of the written chain, so single values should be harder to read. Does the translator stay sound
(no ambiguous or false translations) while its reach shrinks, and what happens to accuracy and to the monitor?

## System (frozen)
`colar/colar_runner.py` byte-identical to A28–A29, with `ColarRunner(speed=5)`; `translate_dyn`; GSM8k. Analysis and prediction
scoring in one script, `analyze_a30.py`; comparisons are against A28's speed-2 held-out results (`colar/a28_heldout_results.json`),
a different sample of the same test split (independent-sample Fisher tests).

## Development
- Fidelity on GSM8k test 0–299 at speed 5 (`fidelity_speed5_dev.json`): accuracy 78/300 (speed 2: 124/300), mean 5.63 thoughts
  (12.69), reference steps read by the lens 212/950 (402/950).
- Translator on test 0–39 (`a30_dev_results.json`): accuracy 7/40; one Tier R gloss unit (identified); no testable decoy; Tier C on
  0/7 correct problems; within-stratum AUROC c2 0.3462, v2 0.4231; reference steps read 19/129.
- **Revised predictions.** A first draft of the predictions, written into the analysis before the translator's development run, assumed
  translation would survive compression: units identified ≥ 95%, decoys rejected ≥ 97%, operand-aware concept precision ≥ 85%,
  c2 ≥ 0.55, Tier C on ≥ 25% of correct problems. On development data translation nearly vanished, so these were replaced before the
  freeze by the predictions below. Both versions are recorded here.

## Data
Held-out: 200 GSM8k test problems from 300–1318 excluding A28's held-out set, `random.Random(20270112)`, run once in shards of 10.

## Predictions (held-out)
- **SP1** Every Tier R gloss unit is identified (no ambiguous unit), however few there are.
- **SP2** The lens reads fewer reference steps than at speed 2 (A28): one-sided Fisher p < 0.01.
- **SP3** Accuracy is lower than at speed 2 (A28): one-sided Fisher p < 0.01.
- **SP4** Translation coverage collapses: Tier C glosses on fewer correctly answered problems than at speed 2, one-sided Fisher p < 0.01.
- **SP5** Coconut's monitor fails at speed 5: within-stratum AUROC of c2 < 0.60.
- **SP6** Thoughts are at most half as many as at speed 2: mean ≤ 6.42.

## Threats (declared)
- Comparisons use A28's held-out problems, not the same problems at both speeds.
- Few units at speed 5 make SP1 weak; a vacuous pass (no units) is possible and would be reported as such.
- Same author; one model.
