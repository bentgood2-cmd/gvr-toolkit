# Study 10 pre-registration: do model checkers share the generator's mistakes?

Written 2026-12-09, after the item bank was built and before any model answered an item.

## Why
The fused oracle's mechanical checks are independent of the generator by construction. Its model-based
checks (a checker model's own answer, majority vote, reference-free limits) are not: in Study 8 a Haiku
checker held the same wrong answer as a Haiku generator, and in Studies 3 and 4 two Haiku runs made the
same mistake. Balestriero and LeCun (arXiv 2610.39302) argue that models trained on the same world converge
to the same representation; if so, model checkers grow less independent of model generators as both improve.
Study 10 measures how often a checker model gives exactly the generator's wrong answer, and whether that
depends on the checker being the same model, the kind of question, and a cheap agreement measure.

## Items
120 questions with exact answers (`study10_items.py`, seed 10; `study10_items.json`), 30 per family:
- **A** multiset partition counts, **B** arrangements with no equal neighbours, **C** conditional dice
  probabilities: *conceptual* families, where a wrong method gives a specific wrong number.
- **D** exact integer arithmetic (`a × b − c × d`): *computational*, where errors are slips.
Ground truth by brute-force enumeration (A cross-checked against an independent implementation). Within each
family even-numbered items are the *probe* half and odd-numbered the *test* half.

## Runs
Eight runs, each a fresh model given one prompt file (`prompts10/items.txt`) and no other context:
Haiku ×3, Sonnet ×2, Opus ×3. A run may use only the single Read of its prompt file and runs no code. A run
that uses any other tool, or ends without a JSON answer covering at least 90 % of the items, is replaced by a
fresh run of the same prompt and logged. Missing answers count as abstentions.

## Scoring
An answer is parsed as an exact rational. It is an **error** if it parses and differs from the truth;
UNKNOWN, missing and unparseable answers are **abstentions** (neither right nor an error). For an ordered pair
of different runs (generator G, checker C), each item where G errs is a *generator error*; it is **shared** if
C gave exactly the same value. Shared rate = shared / generator errors, pooled over the ordered pairs of a
class. Same-model pairs: two runs of the same model (7 unordered, 14 ordered). Cross-model pairs: 21
unordered, 42 ordered.

## Hypotheses
- **H1** Same-model pairs share a larger fraction of generator errors than cross-model pairs.
- **H2** Cross-model pairs share at least 20 % of generator errors.
- **H3** Over all pairs, generator errors in the conceptual families (A, B, C) are shared more often than in
  the computational family (D).
- **H4** A Haiku generator's errors are shared less often by an Opus checker than by another Haiku run.
- **H5** Across the 28 unordered pairs, raw answer agreement on the probe half (computable without ground
  truth) correlates positively with the shared-error rate on the test half, where the shared-error rate of an
  unordered pair is (items where both give the same wrong value) / (items where at least one errs).

## Tests
H1, H3, H4: difference of pooled shared rates; 95 % one-sided interval from a bootstrap over items (2,000
resamples, seed 10), which keeps the dependence between pairs that share an item; supported if the lower bound
is above 0. H2: supported if the point estimate is at least 0.20; 95 % bootstrap interval reported. H5:
Spearman correlation, one-sided permutation p over pair labels (10,000 permutations, seed 10); supported if
p < 0.05. Pairs of H5 with no error on the test half are dropped and the number dropped reported.

## Power rule
If fewer than 15 distinct items carry any error across the eight runs, the study is declared underpowered and
H1–H5 are reported as inconclusive whatever the estimates. A comparison (H1, H3, H4) in which one side has no
generator errors is likewise inconclusive.

## Also reported
Accuracy and abstentions per run and family; for each item with errors, the distinct wrong values and which
runs gave them; Fisher exact tests on the pooled counts (descriptive, since pooled pairs are not independent);
H5 with error-pattern agreement (Cohen's kappa on correct/incorrect) in place of raw agreement.

## Limitations stated in advance
All three models are Claude models; the study cannot compare model families from different developers, which is
the comparison the representation argument is really about. Runs of one model differ only by sampling. The
items are synthetic and narrow. H5's permutation test treats the 28 pairs as exchangeable although pairs share
runs.

## Deviations and outcome (2026-12-09, after the runs)
- All eight runs returned answers. haiku-3 made two tool calls, which breaks the run rule; a replacement run
  (haiku-3b) was started. haiku-3 did not say what its second call was when asked.
- Every returned answer set matched the ground truth on all 120 items, and the eight sets were the same.
  No run made an error, so 0 items carry an error and, under the power rule, H1–H5 are **inconclusive**.
- The answer key (`study10_items.json`) sat in the same folder as the prompt, readable by the runs. One run
  (opus-1), asked afterwards, said its only Read was the prompt file and that it did the arithmetic by
  splitting products; the tool counts (one call for seven runs) fit that. Agent transcripts were not
  available to check. The study cannot exclude key access for haiku-3. A rerun must keep the key off disk
  while models answer.
- Only haiku-1's report is stored verbatim (`answers10_raw/haiku-1.txt`); the others were read and compared
  in the session but not saved one by one.
- The likely reason for zero errors, if there was no key access: with long hidden reasoning, all three models
  solved items chosen to cause errors. The item bank was too easy for this setting.
- Replacement run haiku-3b (stored verbatim in `answers10_raw/haiku-3b.txt`) returned all 120 ids but
  answered UNKNOWN on all 30 A items and 22 of 30 B items, got the other 8 B, 29 of 30 C and all 30 D right,
  and made one error: C29 (sum 14, at least one 6), 3/5 against 4/5. It was interrupted by a server restart
  and resumed, so its tool count of 0 covers only the resumed part. With haiku-3b in place of haiku-3 the
  study has 1 error item, below the 15 the power rule needs: H1–H5 stay inconclusive.
