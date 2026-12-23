# Run log, Amendment 26

- 13:39 UTC: freeze written and verified from `/home/claude/a26` (both manifests pass).
- The held-out command re-checked `MANIFEST_A26.sha256` from `neuralese-translator/`, where its relative entries (the pre-registration
  and the round's scripts) do not resolve. The check failed, so the `&&`-chained M7 run was skipped; the `;`-chained M8 run
  (`score6.py heldout8 … m8`) and the analysis then ran. The analysis stopped at the missing M7 file before printing anything, so no
  held-out number was seen. Defect: a freeze check run from the wrong directory (counted in the paper's defect list).
- Re-verified both manifests from `/home/claude/a26`: every frozen file unchanged. M8's held-out output (`a6_heldout8_m8.json`,
  13:43 UTC) was produced by the frozen code and is kept as is. M7 had not been run on heldout8; it was then run once, followed by the
  analysis.
