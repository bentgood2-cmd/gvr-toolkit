# Round 16: ordinary sentences
Round 15 told Argot the type of every sentence. Here Qwen2.5-1.5B (base, as released) reads each sentence itself and writes it in Argot's small language ("Emma -> the library", "David -> where Sarah was", "nobody moves"). Argot runs the program and keeps the state.
Teaching: twelve worked examples in the prompt, nothing else. The rivals are the same model with (a) no examples, asked directly; (b) the same twelve sentences shown with the rooms before and after, given the whole story at once; (c) the same, one sentence at a time, keeping its own notes.
In rehearsal on the development wordings, 83% of sentences were read right and Argot reached 82% at five sentences.
Confirmatory: `python3 r16.py r16.json test 1600`, once. 31 wordings, new names and new rooms. The model has not been run on these wordings. They were written by the author's assistant, not collected, and share no main verb or key phrase with the development wordings or the examples.

- M1 At least 70% of single sentences are read exactly right.
- M2 No kind of sentence is read right less than 40% of the time.
- M3 Five-sentence stories: Argot places at least 72% of people correctly.
- M4 That is at least 20 points better than the best of the three rivals (95% interval above 8).
- M5 Eight-sentence stories: at least 60%.
- M6 Keeping its own notes does not help the model: at five sentences (c) is no more than 5 points better than (a).
- M7 Control: running another story's readings gives at most 50% at five sentences.
Reported without a prediction: the model answering from Argot's note, and the same script on SmolLM2-1.7B.
