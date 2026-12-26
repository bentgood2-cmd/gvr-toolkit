# Round M2: after the dev run, before the held-out run

Written 26 December 2026, after `run_m2.py dev` completed and before any held-out measurement.

**Dev results** (`results_m2_dev.jsonl`): the style rule chose "examples" (10/21 right; plain and strict 9/21). On the element
questions the model often answered with the element's name instead of its symbol, which first-word scoring counts as wrong.
21 questions ran; 20 one-hop and 10 two-hop answers were right.

| Edit | PC (one-hop, vs four decoys) | USE (two-hop, vs four decoys) | SPEC (two-hop vs copy) |
|---|---|---|---|
| E0 | 6/20 | 6/10 | 4/10 |
| E1 | 12/20 | 8/10 | 8/10 |
| E2 | 8/20 | 3/10 | 7/10 |
| E3 | 14/20 | 8/10 | 9/10 |
| E4 | 14/20 | 8/10 | 9/10 |

**No amendment.** The tested edit stays E1, as pre-registered, and S1–S7 and the reading rule are unchanged. E4 scored
slightly higher than E1 on the positive control (14/20 against 12/20), but that difference rests on 20 questions. Switching
would also turn the replication into a new selection. Round A30 of the neuralese study showed what predictions revised on a
small dev sample can do.

**Recorded before the held-out run, not a change to any prediction.** E1's positive-control rate on dev (60 %) is close to the
line. If the held-out rate is similar, S2's Wilson interval may include 50 %, making S2 UNDECIDED. By the reading rule, S3–S6
would then be uninterpretable, whatever their verdicts. E0 showed more use on this model's dev set (6/10) than on Qwen's.

This file and the raw dev results are hashed into `MANIFEST_M2.sha256`. Following round M1's lesson, the summary file, which
the held-out analysis rewrites, is not hashed.
