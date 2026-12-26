# Round M1: after the dev run, before the held-out run

Written 26 December 2026, after `run_m1.py dev` completed and before any held-out measurement.

**Dev results** (`results_m1_dev.jsonl`, summarised by `analyse_m1.py` in `results_m1.json`): 21 practice questions ran;
18 one-hop and 12 two-hop answers were right.

| Edit | PC (one-hop, vs four decoys) | USE (two-hop, vs four decoys) | SPEC (two-hop vs copy) |
|---|---|---|---|
| E0 | 3/18 | 2/12 | 4/12 |
| E1 | 14/18 | 9/12 | 8/12 |
| E2 | 6/18 | 5/12 | 7/12 |
| E3 | 12/18 | 9/12 | 8/12 |

**Selected edit:** E1, by the pre-registered rule (highest PC).

**No amendment.** The draft predictions R1–R6 and the reading rule stand unchanged. The smoke-test concern, that the one-hop
control could not be passed by these edits, did not hold on the full dev set: E1 passed it on 14 of 18.

**Caveat recorded before the held-out run, not a change to any prediction.** E1 differs from E0 only by also editing the last
third of the layers, which the gpt-oss study left out because edits there can act almost directly on the output. A bridge's
readout direction can overlap its answer's (copper's nearest neighbours include "Cu"), so part of an E1 effect may be a
direct effect on the answer word rather than the removal of an intermediate step. The pre-registered guard is R5 (SPEC):
the two-hop harm must exceed the harm to copying the same answer word. On dev it was 8/12, not yet decisive.
