# Amendment 18 — the unit check, repaired with a dependency parser

Written 2026-12-21 UTC after Amendment 17's confirmatory run (U1–U6 final), BEFORE the held-out set below has been run.

## Why
A17's unit check failed on fresh problems because its head-noun rule (last word after the number) picked non-nouns ("11 trees
initially", "10 crackers left", "4 feet taller", "87 bird families living"). This round replaces word position with a dependency
parse and tests the repaired rule on a new held-out set; the rule is not changed after this pre-registration.

## Held-out set, reserved first
300 SVAMP problems never run through CODI-Llama (A16's GPT-2 held-out set minus A16's Llama set, the dev 100 and A17's 200),
`random.Random(20270101)` (`splits_a18.json`). Larger than A17's 200, because A17 had only 52 verified units.

## Disclosed before this pre-registration (development: A16's GPT-2 900 and Llama 120 rows, and A17's Llama 200 rows)
`units_pos.py` (v3): unit = (lemma of the noun the number modifies by a nummod/quantmod/compound arc, lemma of an attached "of"
noun), from spaCy 3.8.21 with en_core_web_sm 3.8.0 (versions and model hash in `spacy_versions.txt`); numbers not attached to a noun
have no unit; v2's mismatch and comparison rules are reused unchanged. `test_units_pos.py` covers A17's failure cases.
Development results, v2 → v3: GPT-2 900, mismatches on wrong vs right units 52/138 vs 19/92 → 38/138 vs 5/92 (p 0.0043 → 9.1e-6),
precision 47/71 → 38/43, AUROC gain +0.025 → +0.023, MH OR 0.44 → 0.17; Llama 120, 10/24 vs 3/20 → 8/24 vs 0/20, precision 12/13 →
8/8, gain +0.050 → +0.044; A17's Llama 200 (where v2 failed), 5/25 vs 6/27 → 5/25 vs 1/27 (p 0.70 → 0.079), precision 4/11 → 5/6,
gain +0.007 → +0.019, MH OR 0.99 → 0.17. A17's held-out rows motivated the repair, so they are development data here.

## System (frozen)
CODI-Llama-3.2-1B; `audit16.py`; `units_pos.py` (v3) with A17's `units.py` (v2 rules) and `relevance.py`; monitor v3' = v2 −
(verified units with a v3 unit mismatch); statistics from `codi_gpt2/monitor_stats.py`; reference distractors from
`svamp/distractor.py` (scoring only).

## Predictions (held-out, CODI-Llama, 300 SVAMP problems)
- **V1** Verified units on wrong answers have a unit mismatch more often than on right answers: one-sided Fisher exact p < 0.05.
- **V2** ≥ 70% of verified units with a unit mismatch use a reference distractor.
- **V3** AUROC of v3' exceeds AUROC of v2 by ≥ 0.01.
- **V4** MH odds ratio (by reference steps) of correctness for "a verified unit with a unit mismatch is present" is < 0.5.
- **V5** Replication of A16/A17: verified units on wrong answers use a reference distractor more often than on right answers,
  one-sided Fisher exact p < 0.01.
- **V6** Replication: MH odds ratio for "refuted value present" has a 95% CI upper bound < 1.

## Threats (declared)
- The repair was designed from A17's held-out failures; only this set is confirmatory.
- The check flags few units (high precision, low recall): it misses same-unit distractors and category sums.
- Parser errors on unusual phrasing; versions pinned.
- Same author; one model; SVAMP only.
