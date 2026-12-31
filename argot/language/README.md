# Round 15: an ordinary language model
Qwen2.5-1.5B, as released, reads short stories about three people in four rooms. Pre-registration `PREREG_R15.md`, run once with names and rooms it had not been tested on. **8 of 8 held.**

| | Needed | Got |
|---|---|---|
| L1 recall when nobody moves | 95% | 100% |
| L2 moved person right after "goes to" / "is now in" | at most 88% / at least 97% | 66.7% / 100% |
| L3 sentences that point through a person (follow, bring, swap) | at most 55% | 40.4% |
| L4 no invented moves (not, stays, phones) | 95% each | 100% each |
| L5 swap the last sentence's thoughts / the opening's | at most 5% / at least 90% follow | 0% / 100% |
| L6 last word of the question, layer 12 / 24 | at most 5% / at least 80% | 0% / 96% |
| L7 five sentences: alone / compiled / note | at most 60 / at least 80 / 95% | 56.1 / 94.4 / 99.4% |
| L8 note of a wrong state / gain from rewording alone | at most 55% / 10 points | 53.9% / 0 |

**No running state:** nothing at the end of a story says where people are. The answer is put together at the end of the question.
**Bug report:** "goes to" often does not register (wording); sentences that point at a room through a person fail however they are worded (no state to look up).
**Runtime:** Argot keeps the state and tells the model.

## SmolLM2-1.7B, same script, no predictions
No running state either (0%). "Goes to" is fine (98%); sentences through a person fail (34.6%). The runtime helps far less: 46% alone, 58% compiled, 66% with the note.

## Limits
- Argot does the tracking. The gain shows that the model can read a stated answer, not that it tracks better.
- The runtime is given each sentence's kind and roles. It does not parse free text.
- The rule table needs 12 labelled examples per kind of sentence.
- The swap test covers an asked person who did not move in the last sentence. It does not rule out a state that patching whole positions would miss.
- Four rooms, three people, one way of asking (chosen in development because it gave perfect recall). Qwen2.5-0.5B was too weak to test.
- That larger models gather state at the last word was already reported by Tang et al. (arXiv:2605.30233).

Weights are not included: `Qwen/Qwen2.5-1.5B` in `/home/claude/qwen15`, `HuggingFaceTB/SmolLM2-1.7B` in `/home/claude/smol`. Files in `dev/` expect the folder above on the path.
