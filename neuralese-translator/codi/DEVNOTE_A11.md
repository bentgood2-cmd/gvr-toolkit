# Amendment 11 — development notes (no deviations)

Written 2026-12-15 UTC after a dev run on dev problems 200–234 and BEFORE any held-out problem was run.
No code or rule was changed after the dev run. `PREREG_AMENDMENT_11.md` and `splits_a11.json` are unchanged (`MANIFEST_A11_pre.sha256`).

Observed on dev (informational): Tier C on 8/20 correct problems; Tier C concept precision 9/10. The one miss (problem 200) is a
valid alternative path: editing the "5 pails" occurrence moves the thoughts reading 11 and editing the "5 liters" occurrence does
not, so the gloss 11 = 5₁ + 6 (pails per day) is what CODI computes, but the reference solution computes 5 × 5 + 6 × 5 and has no
step equal to 11. The operand-coverage rule removed 8 glosses, all constant-padded variants (e.g. "100° / (10 / 5)") of a gloss
that passes in its plain form ("10 × 5").
