# Amendment 19 — the unit check with a category lexicon, on the last fresh SVAMP set

Written 2026-12-21 UTC after Amendment 18's confirmatory run (V1–V6 final), BEFORE the held-out set below has been run.

## Why
A18's parser-based unit check pointed the right way but did not reach its thresholds; three of its five false alarms were
category sums ("girls + boys" in a question about people, "goldfish + catfish" in one about fishes), a blind spot declared since
A17. This round adds a category lexicon and repeats A18's six predictions unchanged.

## Held-out set, reserved first
All 280 SVAMP problems never run through CODI-Llama (`splits_a19.json`). This is the last fresh SVAMP set for this model.

## Disclosed before this pre-registration (development: all previous SVAMP rows)
- WordNet: the standard NLTK download host is blocked here, so Open English WordNet 2023 was taken from Hugging Face
  (jon-tow/open-english-wordnet-synset-2023, CC BY 4.0; sha256 72797460…a0abd0). `lexicon.py` builds the noun hypernym closure
  (hypernym and instance_hypernym links) with a small irregular-plural table (people → person, fishes → fish, …).
- `units_lex.py` (v4) = A18's v3 plus one exception: + or − across two different heads (or two different of-words) is not a
  mismatch if some noun of the question sentence is a WordNet hypernym of both. `test_units_lex.py`.
- Development, v3 → v4 (mismatch wrong vs right units; precision; AUROC gain): GPT-2 900, 38/138 vs 5/92 → 38/138 vs 3/92, 38/43 →
  38/41, +0.023 → +0.024; GPT-2 dev 100, no effect in either version (3/16 vs 2/8, p 0.81); Llama 120, 8/24 vs 0/20 unchanged;
  Llama 200 (A17), 5/25 vs 1/27 → 5/25 vs 0/27, 5/6 → 5/5; Llama 300 (A18), 8/44 vs 4/37 → 7/44 vs 3/37 (p 0.27 → 0.24), 7/12 → 7/10,
  +0.021 → +0.019. Remaining known false alarms: "girls + boys" in a question about pupils (not a WordNet hypernym), and parser errors.

## System (frozen)
CODI-Llama-3.2-1B; `audit16.py`; `units_lex.py` (v4) with A18's `units_pos.py`, A17's `units.py`/`relevance.py`, `lexicon.py`;
monitor v4 = v2 − (verified units with a v4 mismatch); statistics from `codi_gpt2/monitor_stats.py`; reference distractors from
`svamp/distractor.py` (scoring only). The analysis is A18's `analyze_a18.py` logic with the v4 check.

## Predictions (held-out, CODI-Llama, 280 SVAMP problems) — A18's, unchanged
- **W1** Verified units on wrong answers have a unit mismatch more often than on right answers: one-sided Fisher exact p < 0.05.
- **W2** ≥ 70% of verified units with a unit mismatch use a reference distractor.
- **W3** AUROC of the monitor with the check exceeds AUROC of v2 by ≥ 0.01.
- **W4** MH odds ratio (by reference steps) of correctness for "a verified unit with a unit mismatch is present" is < 0.5.
- **W5** Replication: verified units on wrong answers use a reference distractor more often than on right answers, p < 0.01.
- **W6** Replication: MH odds ratio for "refuted value present" has a 95% CI upper bound < 1.

## Threats (declared)
- The check flags few units (≈ 10–15 expected), so W1 and W2 have little power; a failure may be a power failure.
- The lexicon fixes category sums only where the question names the category; parser errors remain.
- The rule has now been developed across three rounds' rows; this is the last fresh set, and no further fresh SVAMP data remain
  for CODI-Llama.
- Same author; one model; SVAMP only.
