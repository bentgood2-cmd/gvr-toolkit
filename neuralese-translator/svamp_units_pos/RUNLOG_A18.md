# Amendment 18 — run log

- 2026-12-21 ~04:16 UTC: held-out run started (frozen driver `run_a18.py`, background).
- The session's cloud environment shut down during a pause while the run was in progress; 12 of 15 shards (problems 0–239 of the
  split) had been written. Shards are saved only when complete, so the shard in progress left no output.
- 2026-12-21 07:40 UTC: the manifest was re-checked and the run resumed with the same frozen driver, which skips completed shards.
  Nothing from the held-out rows was inspected before the run finished.
