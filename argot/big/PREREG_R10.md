# Argot round 10: worlds too big to list. Pre-registration
Worlds of 48,000 states: six parts that questions ask about and one hidden switch that none does. Development: world 0. Test: world 201 (agents with seeds 1 and 2) and world 202 (seed 1),
never generated or looked at before. The learner sees 3,000 thoughts per agent. One run (`r10.py`): learning seeds 1001-1003, test seeds 2001-2003, handoff seeds 3001-3002.
Applicability: an agent under 98% on five-step problems, or under 95% on `switch_memory` after five sentences, is reported but not interpreted.
| # | Prediction |
|---|---|
| A1 | Sizes of the six visible parts right for all three agents |
| A2 | The hidden switch is found as a seventh part with two values, for all three |
| A3 | At least 97% of rules (instruction x part) name exactly the parts the true rule reads, pooled |
| A4 | From the opening sentence alone, the language gets all six answers right after five steps in at least 97% of cases, for each agent |
| A5 | 40-step programs shorten to under 16 steps, same meaning in at least 97% |
| A6 | Goals: a program is found and reaches all six parts in at least 93% of 200 goals per agent; random programs of the same length under 2% |
| A7 | Handoff between the two agents of world 201, all six answers right four steps later: raw under 5%, translated at least 85%, both ways |
