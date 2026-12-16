# Amendment 7 run log

Appended 2026-12-15 UTC; not part of the pre-registration
The first held-out run (started 15:43 UTC on Dec 14) was stopped by the environment after one progress line, before any result
was written or inspected. It was restarted on the same frozen code through `run_heldout_resumable.py`, which calls the unchanged
`audit.py` in shards of 20 problems so that an interruption cannot lose finished work.
