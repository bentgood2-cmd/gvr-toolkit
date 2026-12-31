# Round 18: asking a person, as rarely as possible
Round 17 left misreadings that no amount of agreement with itself could remove. Here Argot may ask about a wording. The answer goes into a phrasebook: the sentence with its people and rooms taken out, and what it means. That wording is never asked about or translated again.
The person is a stand-in that knows the true meaning. No human was asked.
Reading: eight renamings and a vote, with Qwen2.5-1.5B. SmolLM2-1.7B reads the same sentences as a second opinion. When to ask (a wording not yet in the book):
- **votes**: under 90% of the eight versions agree (one model);
- **disagree**: the two models' winning readings differ;
- **careful**: they differ, or both have under 90%;
- never; every new wording; and the same share of wordings chosen by lot.
Confirmatory: `python3 r18.py r18.json test18 1800`, once. 38 wordings written and hashed (`WORDINGS18.sha256`) before any of this was built, by the author's assistant, with new names (Rosa, Peter, Clara) and rooms (tower, lobby, yard, cabin). 60 stories of five sentences and 40 of eight, each set starting with an empty phrasebook, so most wordings come up several times.
Rehearsal on round 17's 33 wordings, five and eight sentences: never 87 and 72%; votes 98 and 94% with 14 questions; disagree 94 and 88% with 12 to 13; careful 98 and 94% with 17.
Asking about every wording gives 100% by construction and is not a result.

- A1 Votes, five sentences: at least 91% of people placed right, asking about at most half of the wordings.
- A2 Votes, eight sentences: at least 86%, asking about at most half.
- A3 Gain of votes over never asking: at least 5 points at five sentences and at least 10 at eight, 95% intervals above 0.
- A4 Votes choose well: at least 3 points better at eight sentences than the same share of wordings chosen by lot.
- A5 A second model is not needed: votes place at least as many people right as disagree does, at both lengths.
- A6 Bad answers are survivable: with 10% of the answers wrong, votes still beat never asking at both lengths.
- A7 Answers do not work as lessons: giving the model 22 answered older wordings as extra examples gains at most 3 points on this round's wordings.
