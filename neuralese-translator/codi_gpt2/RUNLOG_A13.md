# Amendment 13 — run log

- 2026-12-15: the held-out run was started in the background with a 10-minute limit by mistake (it needs about 12). It was
  stopped after 17 of 20 shards (problems 0–339 of the split) were written; the shard in progress was not written (shards are
  saved only when complete). The run was resumed with the same frozen driver (`run_a13.py heldout13`), which skips completed
  shards. No file was changed; the manifest was re-checked before resuming. Nothing from the held-out rows was inspected
  before the run finished.
