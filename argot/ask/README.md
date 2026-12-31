# Round 18: asking a person, as rarely as possible
When a reading is doubtful Argot asks what the wording means. The answer goes into a phrasebook (`book.py`): the sentence with its people and rooms taken out, and its meaning. That wording is never asked about again.
**The person is a stand-in that knows the true meaning. No human was asked.**
Pre-registration `PREREG_R18.md`, run once on 38 wordings hashed before anything was built (`WORDINGS18.sha256`). **6 of 7 held.**

| | Needed | Got |
|---|---|---|
| A1 ask when votes split, five sentences | 91%, at most half of the wordings | 93.9%, 14 of 38 |
| A2 same, eight sentences | 86%, at most half | 91.7%, 14 of 38 |
| A3 gain over never asking (68.3 and 73.3%) | 5 and 10 points, above 0 | 25.6 (17.8 to 33.3), 18.3 (10.8 to 26.7) |
| A4 against wordings chosen by lot, eight sentences | 3 points | 10.0 (3.3 to 16.2) |
| A5 at least as good as a second model's opinion | at both lengths | **93.9 against 96.1%, 91.7 against 92.5%, falsified** |
| A6 one answer in ten wrong | still above never asking | 90.2 and 88.5% |
| A7 answers as extra examples in the prompt | gain at most 3 points | 0.0 |

The A5 difference is small (2.2 points, interval 0 to 5.0; 0.8 points, -2.5 to 4.2), and both rehearsals went the other way. Model alone: 46.7 and 40.0%. Asking whenever either alarm is strong ("careful") took 18 to 20 questions and gave the same result as the second model.
Asking about every wording gives 100% by construction.

## Limits
- A stand-in answers perfectly and instantly, in Argot's own form. Real people may misread the question or disagree.
- Each wording came up about eight times. A phrasebook pays only when wordings recur, and it matches them exactly.
- The wordings were written by the author's assistant.
- A second opinion means running a second model on everything.
- In development (`dev/e3.py`, not kept as data) 15 answered wordings used as prompt examples lowered accuracy on other wordings from 83 to 71%.

`r18_readings.pkl` holds every reading by both models, so other ways of deciding when to ask can be tried without running a model.
