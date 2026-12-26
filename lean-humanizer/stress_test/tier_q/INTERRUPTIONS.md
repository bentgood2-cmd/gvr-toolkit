# Tier Q interruptions (rule fixed in AMENDMENT_Q2.md before the run)

A theorem that is interrupted part-way is not written to `held_Q.json`. It is rerun from the start in the next chunk, and listed here. Its discarded model calls stay in `shim_requests.jsonl` and are identified by their start time `t` (Unix seconds). `report_q.py` excludes them.

| # | Theorem (corpus index) | Interrupted | Cause | Discarded calls (`t`) | Rerun |
|---|---|---|---|---|---|
| 1 | `Matrix.isNilpotent_toLin'_iff` (16) | chunk 2, some time after 2026-12-21T05:07Z, after 2 completed model calls | The workspace environment shut down; the session's worker process was restarted, and all of its processes stopped | `t` = 1797829320.9597, 1797829538.5069 | chunk 3 |
| 2 | `det_gram_ne_zero_iff_linearIndependent` (28) | chunk 4, some time after 2026-12-21T08:55Z, after 2 completed model calls | The workspace environment shut down again; all of its processes stopped | `t` = 1797843250.6829, 1797843296.0042 | chunk 5 |

The model never saw these discarded answers' verdicts, and nothing in the toolkit or harness changed between attempts. Because sampling at temperature 0.1 is not seeded, the rerun is a fresh draw for that theorem.
