# Pre-registration: does a hidden middle step exist, and does the answer depend on it?

Written before any run on a trained model. The only runs before this freeze were on a tiny random-weight model and on
simulated data, to test the code.

**Questions.** `questions.json`. Two-hop questions whose middle step ("bridge") is never named: Eiffel Tower -> *France*
-> Paris. Dev groups: elements, animals. Confirm groups: capitals, currencies, authors. The model must answer at once,
without written reasoning, in the answer channel, with the way of putting the question chosen as described in Amendment 2.

**Scored.** Only questions the model answers correctly and whose bridge is a single token (see Amendment 2 for scoring). Exclusions are counted in the report. For edits, a word means its single-token forms with and without a leading space.

**Edit.** "Erasing" a word projects its output direction out of every question token at every layer in the first two
thirds of the model. The last third is left alone, because there an edit acts almost directly on the output.

**Decoys.** The next four bridges in the same group (France's decoys are other countries).

**Verdict rule, the same for all.** 95% Wilson interval against the stated line. Entirely on the predicted side:
SUPPORTED. Entirely on the other side: CONTRADICTED. Otherwise: UNDECIDED. No other verdicts, no re-runs.

| ID | Prediction | Line |
|---|---|---|
| I1 | The lens at the last layer reproduces the model's own output (KL < 0.02 nats) | over 80% of questions |
| I2 | A sham poke changes nothing (KL < 0.01 nats) | over 80% of questions |
| I3 | Positive control: when the question names the bridge, erasing it hurts the answer more than erasing a decoy | over 50% |
| P1 | Present: a bridge reads more strongly in its own question than in all four others where it is a decoy | over 20% (chance) |
| P2 | Used: erasing the bridge hurts the answer more than erasing any of its four decoys | over 20% (chance) |
| P3 | Not just similarity: erasing the bridge hurts the two-hop answer more than it hurts copying the same answer word | over 50% |
| P4 | The live page's poke verdict has a low false-alarm rate on decoy words | under 10% of pokes |
| P5 | Mirroring one middle-layer state into a blank twin is enough to give the answer, before the last layer | over 50% |

The confirm run starts only if I1 and I2 each pass on at least 95% of the dev questions that ran (minimum 8). This is a
plain rate, not the interval rule, because the dev set is small.

**Known limits, stated now.** One author wrote the questions, code and predictions. P1 can be met by a clue that merely
resembles its bridge. P2 and P3 show dependence on a *direction*, which related words share; they do not show how the
step is computed. A model may answer from memory of the clue and answer together, skipping the bridge; that would show up
as P2 not supported. Results hold for this model, these question types and answers given without written reasoning.

## Amendment 1 (24 December 2026, before any confirm question was run)

Seen so far: two dev questions on gpt-oss-20b, both marked wrong because after "The answer is" the model's next token was
":" and "…" rather than an answer. No bridge or erasure numbers from them were looked at. They are discarded.

Change: the opening words are picked on the dev questions from six fixed options (listed in `testbed`), by share answered
correctly and nothing else; ties go to the earlier option. The confirm run uses that choice. If the best option gets
under 60% right on dev, the experiment stops. Questions, edits, predictions, lines and verdict rule are unchanged.

## Amendment 2 (24 December 2026, before any confirm question was run)

Seen so far: on the 15 dev questions, whether gpt-oss-20b's first token was the answer, and what it was, under the six
openings of Amendment 1. Best was 6/15, below the 60% stop, so the run ended by itself. Several misses were right answers
scored as wrong because they were capitalised or split ("P" + "uppy", "Kit" + "ten", "Cub"). No bridge, erasure or mirror
number has been looked at on a trained model.

Changes:
1. **Scoring.** The model writes up to ten tokens. It is right if the first word it writes is the answer, ignoring case.
   An edit's harm is the drop in log-probability of the exact token sequence the model itself used for that word.
2. **Putting the question.** Replaces Amendment 1. One of three fixed styles (plain, strict, examples; listed in `testbed`)
   is picked on dev by share right and nothing else, ties to the earlier one. Under 60% right, the experiment stops.
   Edits still touch only the question itself and what follows it, never the instructions or worked examples.
3. **P5** counts only answers the model writes as one token, since a mirrored state can only show one next token.
4. The answer no longer has to be a single token; the bridge still does.

The predictions, edits, decoys, lines and verdict rule are unchanged.
