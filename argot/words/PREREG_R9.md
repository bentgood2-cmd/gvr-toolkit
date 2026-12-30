# Argot round 9: thoughts that are not numbers. Pre-registration
Agents whose only memory is one vector, trained on random text worlds; graded on answers only. Development: worlds 0 (8 rooms x 5 things) and 1 (6 x 4 x 3 moods).
Test: worlds 101 (8 x 5, two agents with different seeds), 102 (6 x 4 x 3) and 103 (10 x 6). Maps, conditionals and words are random and have not been looked at. One run (`r9.py`).
Problems for the read test are three-step sequences held out of training (every opening of that form was excluded).
Applicability: an agent under 95% on held-out problems is reported but not interpreted.
| # | Prediction |
|---|---|
| Z1 | The number of states equals the number of true records, for all four agents |
| Z2 | At least 98% of table entries are right, for all four |
| Z3 | The language answers at least 98% of held-out problems, for all four |
| Z4 | The number of parts and their sizes come out right for all four |
| Z5 | At least 95% of the structure labels (keeps, sets, maps, depends on another part) are right, pooled |
| Z6 | 60-step programs shorten to under 10 steps on average, with the same meaning in at least 95% of cases, pooled |
| Z7 | Handoff between the two agents of world 101, both ways: raw within 10 points of passing nothing; translated at least 95% |
| Z8 | Refused: shuffled thoughts, an untrained agent, and the text-in-view model of world 0 (`decorative/`), whose thoughts move 17% of its answers |
