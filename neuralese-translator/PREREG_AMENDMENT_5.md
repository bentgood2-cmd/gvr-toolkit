# Amendment 5 — transplant verification

Written 2026-12-14 UTC after Amendment 4's confirmatory run (D1–D6 final), BEFORE any code for this amendment exists.
Motivation: item-level verification cannot separate two glosses that imply the same answer for that item (T2 column collisions in M5;
"× 0" items in the arithmetic models). Those items were either accepted on the generator's word (M5: 98.2–98.9% fault detection)
or abstained (≈1–1.5% coverage loss).

## Change under test
- **V_trans:** for a gloss "latent k of item i holds v", transplant item i's own latent k into host problems drawn from the dev pool and require
  every host's answer to equal the gloss's implied answer for that host. Hosts are chosen (seeded) so that, together, they separate v from
  every other value the latent could hold; if that cannot be achieved with ≤ 6 hosts, V_trans fails (abstain).
- New verifier = V_sub + V_trans, plus V_int when V_int is informative (V_int is skipped, not failed, when fewer than 3 informative
  alternatives exist, because V_trans now carries the evidence).
- Old verifier (V_sub + V_int, Amendments 1–4) is run on the same items for comparison.
- Vocabularies are rediscovered on dev with the Amendment-4 pipeline (unchanged). Models: M2 (chain, obfuscated), M3 (tree), M4 (table),
  M5 (two tables). Fresh held-out `data/heldout6.json` (seed 20261219), run once.

## Predictions (heldout6, correctly answered items, new verifier unless stated)
- **E1** M5: random-fault and wrong-symbol detection on latent 1 ≥ 99.5% (old verifier, same items: below 99.5%).
- **E2** M5: latent-1 precision ≥ 99% and coverage ≥ 90%.
- **E3** M2: coverage ≥ 99.5% with precision ≥ 99% (the "× 0" items become verifiable).
- **E4** Clean false-reject ≤ 2% on each of M2, M3, M4, M5.
- **E5** Random and off-by-one detection ≥ 99.5% on each of M2, M3, M4, M5.

## Threats (declared)
- V_trans assumes a latent's meaning does not depend on the problem it came from. A model that encodes context-dependent meanings would fail it.
- Hosts come from dev; same author for method and predictions.
