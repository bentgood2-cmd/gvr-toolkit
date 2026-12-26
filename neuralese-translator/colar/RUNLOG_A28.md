# Run log, Amendment 28

- 03:38 UTC: freeze written and verified from /tmp (absolute paths); held-out run started, guarded by the same check.
- The frozen analysis script computes the metrics but does not apply the predictions. `score_a28.py` applies CL1–CL7 with the
  thresholds written in the pre-registration. It was written at 03:39 UTC, while the held-out run was in progress and
  before any held-out output existed (no shard file yet), and is hashed in `MANIFEST_A28_score.sha256`.
