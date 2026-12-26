# A17 run log: correction to the published manifest (0.34.0)

Found on 26 December 2026 while building the reproduction kit (`../reproduce/`), which compares every file in the
repository with the workspace it was copied from.

**What was wrong.** The `MANIFEST_A17.sha256` published in 0.18.0 was copied from the workspace at 02:49:37 UTC on
21 December 2026. The freeze was completed 50 seconds later, at 02:50:27, when seven lines were added: the merged
CODI-Llama checkpoint (`merged_bf16.safetensors`) and six CODI audit and scoring scripts the analysis imports. The
held-out run started after that (first shard written at 02:54:26), so the 26-line manifest is the one the run was frozen
under. The repository kept the 19-line copy.

**Effect.** None on any result. The 19 published lines are identical to the first 19 of the frozen manifest; the seven
added lines hash files that are in the repository unchanged (`../codi/audit*.py`, `../codi/route_score.py`) or whose hash
is published elsewhere (the merged checkpoint, `reproduce/layout.json`). Neither manifest's own hash had been
published, so no other record refers to the old copy.

**Correction.** `MANIFEST_A17.sha256` is replaced by the frozen 26-line manifest (SHA-256 `f350f4b3f171f3ec…`). The
superseded copy remains in the git history (0.18.0). This is counted as a defect in the paper (§7).
