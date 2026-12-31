# Round 17: the GVR loop on every translation
Round 16 accepted every reading as it came, and 67.7% were exactly right. Here each sentence goes through generate, verify, repair, with Qwen2.5-1.5B as released:
- **Generate:** translate the sentence eight times, with people and rooms swapped around differently each time, and swap back.
- **Verify:** a true reading does not depend on names. The reading most versions agree on wins, among those that make sense (nobody moved twice, nobody sent to themselves, only names the sentence uses).
- **Repair:** 38 or so unlabelled sentences in older wordings go through the same check. Those read identically all eight times become extra worked examples in a second prompt. Both prompts then vote (16 translations per sentence).
No right answer is used anywhere except the twelve examples of round 16.
Confirmatory: `python3 r17.py r17.json test17 1700`, once. 33 new wordings, written and hashed (`WORDINGS17.sha256`) before the checker was built, by the author's assistant, with new names (Lucy, Mark, Nina) and rooms (studio, barn, hall, shop).
Rehearsal on round 16's wordings gave 70, 76 and 84% (single, renamed, loop) and 72 to 89% on five-sentence stories.

- P1 Single sentences: the loop reads at least 75% exactly right and beats a single translation by at least 8 points (95% interval over wordings above 0).
- P2 Renaming and voting alone gains at least 3 points.
- P3 At least 90% of the examples it teaches itself are right.
- P4 Five-sentence stories: at least 78% of people placed right, at least 8 points over single translations, interval above 0.
- P5 Eight-sentence stories: at least 68%, and at least 5 points over single translations.
- P6 Voting does not rescue the model on its own: the same eight renamings gain it at most 8 points at five sentences, and the loop is at least 20 points above that.
- P7 Agreement is not proof: of readings backed by 90% or more of the votes, at least 3% are still wrong.
Reported without a prediction: the same script on SmolLM2-1.7B.
