# Round 15: a general-purpose language model
Subject: Qwen2.5-1.5B (base, sha256 a961db72...), never adapted for this. Short stories about three people in four rooms, eight kinds of sentence, questions about where someone is. Only its answers among the four rooms are used.
Background: Tang et al. (arXiv:2605.30233) report that larger models do not update a running state but gather it at the last word once asked. Development, with the names and rooms in `world.py`, agreed.
Confirmatory: `python3 r15.py r15.json new 1500`, once. New names (Emma, David, Sarah), new rooms (library, garage, bathroom, bedroom), new stories. The model has not been run on these words. Same model and same sentence frames as in development.

- L1 It can recall: with no movement, at least 95% right.
- L2 The words "goes to" are a bug, not movement itself: the person who moved is right at most 88% of the time after "goes to the", and at least 97% after "is now in the".
- L3 Sentences that point at a room through a person ("goes to where B is", "brings B over", "swap places"): people who moved are right at most 55% of the time overall.
- L4 It does not invent movement: after "does not go", "stays" and "calls on the phone", at least 95% right for each.
- L5 No running state: swapping all thoughts of the last sentence between two stories changes the answer to the other story's at most 5% of the time; swapping those of the opening, at least 90%.
- L6 The answer forms late, at the end of the question: swapping one layer there does so at most 5% of the time at layer 12 of 28 and at least 80% at layer 24.
- L7 Argot as runtime, five-sentence stories: the model alone at most 60% right; with sentences compiled through Argot's state at least 80%; with a one-line note of that state at the end at least 95%.
- L8 It is the state that helps: with a wrong state (which is right by luck about 40% of the time) the note gives at most 55%, and rewording without any state gains at most 10 points.
The rule table comes from 12 labelled one-sentence examples per kind.
Reported without a prediction: the same script on a model from another family.
