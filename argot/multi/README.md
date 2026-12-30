# Argot version 4: two released models

New: it finds the register thoughts itself; instructions are raw sentences; new wordings are learned from what they do to a thought; self-repair weights each
route by its record and keeps the original measurements as evidence.

## Rounds 4 and 4b (pre-registered)
Coconut-GPT2 was refused in round 4, so all its predictions failed there: a fixed 60% cutoff measured 57%. That test was changed, and Coconut was re-registered
with new seeds as round 4b. CODI: 10 of 11 held. Coconut, round 4b: 8 of 11 held.

| | CODI (round 4) | Coconut (round 4b) |
|---|---|---|
| U1 registers found | thought 1; 3 and 5 | thought 2; 5 |
| U2 language right, at least 95% | 99.4% (895/900) | **89.2% (803/900), falsified** |
| Model itself right | 93.9% (845/900) | 58.1% (523/900) |
| U3 language beats model by 2 / 25 points | +5.6 | +31.1 |
| U4 scrambled under 5% | 0.7% | 0.8% |
| U5 shuffled thoughts refused (and GPT-2 before latent training) | yes | yes |
| U6 meanings match the model on fresh cases, 90% / 80% | 91.4% (255/279) | **75.4% (181/240), falsified** |
| U7 a misreading found | yes | yes |
| U8 new instruction from 1, 3, 5 examples | 100, 100, 100% | 62.5, 83.3, 91.6% |
| U9 32-step programs: compiled / best chain; 15-point margin | 98.3% / 88.3%, **margin falsified** | 94.2% / 71.7% |
| U10 word problems at 32 steps, under 3 | 1.88 | 2.37 |
| U11 new wordings: language beats model by 10 (Coconut) | (38.0% against 43.7%) | **22.4% against 32.4%, falsified** |
| U12 same wrong answer under 5% | 0/55 | 9/377 |

## Reading this fairly
- The language is more accurate than the model because it keeps the rule and drops the slips. That holds only on sentences whose meaning it has.
- In new wordings it is *less* accurate than the model: it leaves some sentences unknown, and where the model misreads one, it faithfully copies the misreading.
- Both models hold |a - b| when a subtraction goes below zero (development data).
- Scope: whole numbers 1-60, up to three sentences, templates I wrote. The two models share a base network (GPT-2) and differ in training.
- `score.py` is the only file that knows arithmetic. `dev/` holds exploratory scripts, moved here afterwards.
