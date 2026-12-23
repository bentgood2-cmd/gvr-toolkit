# Amendment 20 — what an inserted distractor does to verified thoughts (GSM-Plus, CODI-GPT2)

Written 2026-12-21 UTC after Amendment 19's confirmatory run (W1–W6 final), BEFORE the held-out set below has been run.

## Data
GSM-Plus [qintongli/GSM-Plus, test split, CC BY-SA 4.0; sha256 885c279b…f4041], perturbation "distraction insertion": each of the
1,319 GSM8k test problems with one inserted irrelevant sentence, same answer, same reference solution. `gsmplus_data.py` maps every
item to its GSM8k seed (1,319/1,319). **Inserted numbers** (`inserted.py`, scoring only) = numbers in the perturbed question whose value
is not among the seed question's numbers; 1,070/1,319 items have at least one.

## Disclosed before this pre-registration (dev = 100 items, `splits_a20.json`)
- Both models collapse under distraction insertion. CODI-GPT2: 7/100 on perturbed dev items; on 25 of them, seed 8/25 vs perturbed
  1/25. CODI-Llama: 2/30 perturbed; on 40 further dev items, seed 21/40 vs perturbed 6/40 (all 6 also seed-correct).
- The frozen A19 unit check barely fires here (GPT-2 dev: 1 flagged unit in 100 items; Llama dev: 3 verified units in 30 items).
  CODI-Llama is therefore not run (≈ 27 s per item, almost no verified thoughts); this round is CODI-GPT2 only.
- GPT-2 dev flip analysis: of 42 seed-correct items, 36 were answered wrongly after insertion; 12 of the 36 had a verified (Tier C)
  thought, 4 of which used an inserted number; 4 of the 6 still-correct items had a verified thought, none using an inserted number.
- Tooling: a dev analysis imported A18's `eval_units.py`, which loads the SVAMP data shim and silently replaced the GSM-Plus
  questions (a KeyError exposed it); `eval_units_gp.py` loads the GSM-Plus shim instead. A19's Mantel–Haenszel defect (None for an
  odds ratio of 0) is fixed in `monitor_stats_v2.py` (regression test `test_monitor_stats_v2.py` on A19's tables); earlier rounds keep
  the old module.

## Held-out set
Every GSM-Plus distraction-insertion item not in dev whose GSM8k seed CODI-GPT2 answered correctly in earlier runs (A13–A15 and the
fidelity run): 512 items (`splits_a20.json`, key `heldout_gpt2_seedcorrect`), run once with the frozen gate-free translator
(`audit16.py`). A **flip** = answered wrongly after insertion.

## Predictions (held-out, CODI-GPT2, 512 seed-correct items)
- **Y1** Flip rate ≥ 60%.
- **Y2** A verified thought using an inserted number is more common on flipped than on still-correct items: one-sided Fisher p < 0.05.
- **Y3** Among flipped items with a verified thought, ≥ 20% have one using an inserted number.
- **Y4** ≥ 90% of items with a verified thought using an inserted number are flipped.
- **Y5** Gold-free: MH odds ratio (by reference steps; `monitor_stats_v2`) of a correct answer for "refuted value present" has 95% CI
  upper bound < 1.
- **Y6** Gold-free: of items with a unit-mismatch flag (frozen A19 check), ≥ 80% are flipped (falsified if there are none).

## Threats (declared)
- Restricting to seed-correct items conditions on an earlier run of the same model; it isolates flips but excludes problems the model
  never solved.
- "Inserted number" misses inserted word-numbers ("seven eggshells") and counts a seed value repeated in the inserted sentence as not
  inserted.
- Still-correct items will be few (≈ 15%), so Y2 and Y4 rest on a small group.
- GSM8k seeds of these items were run through CODI-GPT2 in earlier rounds; the perturbed items were not, apart from dev.
- Same author; one model.
