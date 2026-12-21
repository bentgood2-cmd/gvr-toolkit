# Amendment 19 — run log

- 2026-12-21: held-out run started (frozen driver `run_a19.py`, background).
- The session's cloud environment shut down during a pause while the run was in progress; 9 of 14 shards (problems 0–179 of the
  split) had been written. Shards are saved only when complete, so the shard in progress left no output.
- 2026-12-21 13:41 UTC: the manifest was re-checked and the run resumed with the same frozen driver, which skips completed shards.
  Nothing from the held-out rows was inspected before the run finished.
