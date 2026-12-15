# Amendment 7 — addendum (written 2026-12-14 UTC after a 30-problem dev audit, BEFORE any held-out run)

## Dev evidence that prompted it
On 30 dev problems (16 correct, 14 with an executable program, 38 glosses): V_sub passed 31/38, V_int 0/38; wrong-value faults
still passed V_sub 25/38. A diagnostic showed the override works and latents matter collectively: on the 16 correct problems,
zeroing all six fed latents changed the answer 8 times, transplanting all six from another problem changed it 12 times, but
zeroing a single latent changed it only 1–5 times per position. G1–G6 stand unchanged.

## Added measurements and predictions (held-out, correctly answered problems)
- **G7** Zeroing all six fed latents changes the answer on ≥ 30% of problems.
- **G8** Zeroing any single fed latent changes the answer on < 25% of problems, at every position.
- **G9** In the single condition, a donor reading a different value changes the answer more often than a donor reading the same value.
- Reported, not predicted: the rate at which a different-value donor moves the answer to exactly the program-implied answer.

## Implementation changes (no change to the tests' logic)
- Every substitution's answer is recorded, so change rates can be computed.
- Verification results are cached by (thought set, value), so glosses sharing a carrier set are not re-run.
- Per problem, the ablations above (zero all, zero each, transplant all six from one other dev problem) are run.
