# Amendment 27 — The first false acceptance under transplant, and the uniqueness rule

Written 2026-12-24 UTC after Amendment 26, before any model has been run on `data/heldout9.json`.

## Diagnosis (development; heldout8 is now development data)
A26's one wrong acceptance (M8, heldout8 item 660, problem (20, 0, 2, 1, 19, 2, 0), latent 1 true value 22) and its one missed
off-by-one gloss are the same case (`diagnose_a27.py`). The last step multiplies by 0, so intervention is uninformative and transplant
decides. The A5 verifier chose one host for 21 and another for 22, and both passed: two values were accepted for one thought.
All values have prototypes, so host choice was not restricted. Moved into 200 development hosts that separate 21 from 22, the thought
acts as 22 in 196 and as 21 in 1 (`transplant_probe.py`): the single host chosen for 21 was the one exception.

## Repair
**Uniqueness rule** (`harness/verify_unique.py`, class `VerifierU`): a gloss passes only if it passes the A5 transplant verifier and no
other value passes it on the same item and latent; otherwise the latent abstains. Scorer `harness/score7.py` = `score6.py` with the
translation run three times on the same items: uniqueness verifier (`uniq`), A5 transplant verifier (`new`), A1–A4 verifier (`old`).
Discovery and growth are unchanged (transplant verifier). Regression test `test_unique.py`: on item 660 the A5 verifier accepts 21
(red) and the uniqueness verifier rejects it (green); control on M7, 29 of 30 true glosses accepted by A5, all still accepted. PASS.

## Development cost (`score7.py dev` on all eight toy models; `a27_dev_results.json`)
Pooled over M1–M8 (35,889 correct latents): uniqueness coverage 35,813, precision 35,812/35,813; transplant 35,814, 35,813/35,814.
The only difference is one gloss on M5. Random and off-by-one glosses rejected 35,889/35,889 by both. The one wrong acceptance (M4, dev
item 308, latent 2) survives under both: the problem ends in ×0, the reference value is 8 and the accepted value 0; moved into 200
hosts the thought acts as 0 in 177 and as 8 in none. The model stored 0, short-cutting the multiplication by 0, so the gloss is
right about the model and the reference value is not; it is still scored as wrong. On heldout8 (development) the uniqueness rule
removes M8's wrong acceptance and costs no correct gloss (`cost_a27.py`).

## Data
`data/heldout9.json`: 1,500 fresh problems (`harness/make_split9.py`, `random.Random(20270109)`, excluding dev and heldout–heldout8),
run once for each of M1–M8 with its own development state (`results/a7_dev_state_u{1..8}.pkl`). The models' training did not exclude
heldout9; that does not change what a gloss means, and every earlier round shared this property.

## Predictions (heldout9, all eight models)
- **UQ1** Pooled, the uniqueness verifier makes no more wrong acceptances than the transplant verifier.
- **UQ2** Pooled precision of the uniqueness verifier ≥ 99.95%.
- **UQ3** Coverage cost: uniqueness coverage ≥ transplant coverage − 1.0 point on every model.
- **UQ4** Pooled, the uniqueness verifier rejects ≥ 99.9% of random and of off-by-one wrong glosses.
- **UQ5** The uniqueness verifier rejects ≤ 2% of correct glosses on every model.

## Threats (declared)
- Wrong acceptances are rare (one per tens of thousands), so UQ1 can hold with no difference at all.
- "Wrong" means different from the reference algorithm's value; M4's development case shows the model can store another value.
- Same author built the models, the translator and the rule.
