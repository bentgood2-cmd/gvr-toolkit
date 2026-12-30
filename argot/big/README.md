# Round 10: worlds too big to list
48,000 states: six visible parts and a hidden switch no question asks about. The learner sees 3,000 thoughts. Pre-registration `PREREG_R10.md`; 5 of 7 held.

| | 201, agent 1 | 201, agent 2 | 202 |
|---|---|---|---|
| A1 visible part sizes | right | right | right |
| A2 hidden switch found | yes | yes | yes |
| A3 rules right, frozen scorer (97% needed, pooled) | 211/245 | 212/245 | 210/245: **86.1% pooled, falsified** |
| A4 all six answers after five steps, language alone | 100% | 100% | 99.95% |
| A5 40-step programs, under 16 | **18.53** | **18.63** | **16.64** (falsified); same meaning 100, 100, 99.3% |
| A6 goals reached | 200/200 | 200/200 | 198/200 |

A7 held: handoff, all six right: raw 0.5 / 0%, translated 100 / 100%, nothing passed 2 / 0%.
World 202's agent remembers the switch only 77.7% of the time after five sentences, below the applicability line, so its results are reported but not interpreted.
**Why A3 and A5 failed** (`post10.py`, after the fact): one or two stray answers in 3,000 stopped "leaves the switch alone" from being recognised. Every one of those rules named the right part. With stray answers ignored,
world 201 scores 245/245 for both agents and programs shorten to 11.9 and 12.1 steps. `xf.py` now includes that change; the scored version is `r10_frozen/xf.py`, which `MANIFEST_R10.sha256` refers to.
On exact simulators the learner recovered the rules in 12 of 12 worlds; see `sim.py`. `first_agent/` holds an earlier agent design that learned poorly.
