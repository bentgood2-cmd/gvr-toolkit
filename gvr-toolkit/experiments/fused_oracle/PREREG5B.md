# Study 5b pre-registration: the same functions with the domain left unstated

Written 2026-12-08, after study 5's first four runs (0 wrong in 116) and before any 5b code was written.

## Why
In study 5 every model handled every trap. But the prompt named the dangerous regimes ("including |x| as
small as 1e-300"), and naming them is itself a strong check. Code in practice is usually written from a
definition alone. Study 5b removes the domain and accuracy statements and keeps only each definition
(`agent_prompt5b.txt`), then judges the code against study 5's ground truth unchanged. A function that is
right on ordinary inputs and wrong in a regime nobody named is exactly the structured error of study 2,
now produced by a real generator.

## Design
Identical to PREREG5 (checks, thresholds, hypotheses H1 to H6, stopping rule, replacement rule), except:
generators see only the definitions; the header asks for functions "accurate for all valid inputs" without
saying what that means. Runs: Haiku twice, Sonnet, Opus.

## Additional hypothesis
- **H7** The wrong-function rate on trap functions is at least 20 percentage points higher than in study 5.

## Caveat fixed in advance
5b judges code against requirements the prompt did not state. A wrong verdict here means "fails somewhere in
the extended domain", not "violates its instructions". That is the point: it measures latent regime errors.
