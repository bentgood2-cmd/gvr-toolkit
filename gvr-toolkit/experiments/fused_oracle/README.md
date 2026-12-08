# Fused oracle: cross-checking code, mathematics and physics

Code and data behind the paper *Fused Oracles: Cross-Checking Code, Mathematics and Physics*.

- `PREDICTIONS.md`: the five predictions, written before the study ran.
- `fused_oracle.py`: the prototype. Seven hand-built claims (five planted errors) through
  symbolic, numeric, units, code and simulation checks.
- `mutation_study.py`: every single-edit mutant of 20 mechanics formulas (212 errors),
  judged by checks grouped by their source of truth. Writes `study_results.json` and
  `study_rows.json` (one row per mutant).

- `PREREG2.md`: study 2's six hypotheses, written before it ran.
- `study2.py`: 99 systematically generated structured claims in three classes
  (approximations stated as exact, identities true only under hidden assumptions,
  idealised models against richer behaviour). Writes `study2_results.json`.
- `correlation.py`: post-hoc correlation (phi) of misses between checks, labelled as
  post hoc because the pre-registered statistic turned out to be capped.

- `PREREG3.md`, `PREREG4.md`: studies 3 and 4, written before any model answered (amendments and
  deviations are logged in the same files).
- `problems3.py` (42 textbook derivations), `problems4.py` (44 less-standard ones) and
  `verify3.py`, `verify4.py`: every reference re-derived independently (integration, solved
  force or energy equations, or simulation).
- `agent_prompt3.txt`, `agent_prompt4.txt`: the exact prompt each model saw; `answers3/`,
  `answers4/`: their answers, verbatim. `selftest/`: references, planted errors and rewrites
  the harness was run on before collection.
- `study3.py`: the check harness for both (`PROBLEMS=problems4 OUT=study4 python study3.py answers4/*.json`).
- `optimize.py`: post hoc. Cheapest check portfolio and order across every error class.
- `followups.py`: post hoc. Points needed by the random check; majority vote vs consensus.

- `PREREG5.md`, `PREREG5B.md`, `problems5.py`: study 5, 29 numerical functions (25 with a trap such as
  cancellation, overflow or a near-degenerate case inside the stated domain, 4 controls); 5b gives the
  same functions as definitions only. `verify5.py` checks every reference at 60 against 150 digits;
  `selftest5/` holds the careful and naive implementations the harness was proven on before collection.
- `study5.py` runs candidate code only in a separate interpreter (`sandbox5.py`); `runs5/`, `runs5b/`
  hold each model's module verbatim. `posthoc5_zero.py`: the interior zero of log(sinh x) that a model,
  not the design, found.

- `PREREG6.md`, `problems6.py`: study 6, 36 generated problems (12 composite rigid bodies, three
  questions each) whose answers cannot be recalled. `verify6.py` checks every reference against
  numerical integration of the mass distribution and simulation of the pendulum. `selftest6/` holds
  the references and planted errors the harness was run on before collection; `answers6/` the answers
  verbatim; `analysis6.py` scores the pre-registered hypotheses
  (`PROBLEMS=problems6 OUT=study6 python study3.py answers6/*.json && python analysis6.py`). The
  updated `study3.py` (majority vote, example fallback) reproduces studies 3 and 4 row for row.

- `PREREG7.md`, `study7.py`: study 7, which limits catch a dropped term. Plants every one-term omission in the
  122 verified references of studies 3, 4 and 6 (370 non-equivalent errors) and scores hand-chosen limits,
  every parameter to zero, and every parameter to zero and infinity, by the same procedure. Reads the
  studies' row files for the model answers (false alarms, real errors). `python study7.py`.

- `PREREG8.md`, `make_prompts8.py`, `prompts8/`, `checkers8/`, `study8.py`: study 8, the same limits without a
  reference. Blind checkers (Opus and Haiku) gave the leading behaviour of every problem as each parameter goes to
  zero; `study8.py` scores the study 7 errors and the correct answers against those (`GVR_PATH=../.. python
  study8.py`, using `gvr.limits`). `posthoc8.py`: post hoc, a two-step convergence rule and detection without
  checker answers that restate the full answer.

- `sensitivity78.py`: post hoc, studies 7 and 8 re-run with each arbitrary setting varied (extreme 1e-5 to
  1e-9, tolerance 1e-2 to 1e-4, 3 to 10 draws, five seeds).
- `PREREG9.md`, `study9.py`: study 9, the second-extreme convergence rule (`confirm_eps` in `gvr.limits`) on
  3,000 fresh synthetic formulas with slow, fast and logarithmic corrections.

Run from this folder: `python fused_oracle.py`, `python mutation_study.py`,
`python study2.py`, `python correlation.py`, `python verify3.py`, `python study3.py answers3/*.json`
(needs `sympy`, `scipy`, `numpy`, `mpmath`).

Study 9 headline: re-checking a failing limit at a second extreme cut false alarms on slowly converging
power laws from 331 to 9 in 1,000, at the cost of 4.5 % of constant-factor errors (some 23 % off); it changed
nothing on fast corrections and did not help logarithms, where the single check flagged every correct answer.
Five of six hypotheses supported (H6, the cost of at least 5 %, came in at 4.5 %). `confirm_eps` stays off.

Robustness (post hoc): across every varied setting, study 7's hand-chosen limits caught 61 % and every parameter
to zero 96-99 %, with no false alarm; study 8's detection stayed at 95-98 % with all real errors caught, but its
false alarms ranged from 6 to 42 of 725 with the extreme value, so its H2 holds only at the pre-registered one.

Study 8 headline: with no reference, a blind Opus checker's answers for every parameter going to zero caught
361 of 370 planted dropped terms (97.6 %) and all 7 real errors, flagging 18 of 725 correct answers (2.5 %). Every
Opus false alarm came from a correct leading behaviour that converges too slowly for one numerical check at 1e-7
(a logarithm, a square root, a fractional power), not from a wrong reduced answer. Haiku was nearly as good
(361 of 370, 17 false alarms); its one misconception (the rolling ball's period, two items) was the same one a
Haiku generator had made, so it passed that real error, and it caused 5 of Haiku's false alarms. 42 % of checker
answers restated the full answer; without those, 321 of 370 (87 %, post hoc). 16 flags come from planted errors
undefined at the extreme, which any answer would flag. Four of six hypotheses supported (H5, H6 not). The
false-alarm rate depends on the extreme value (6 to 42 of 725 across the robustness runs).

Study 7 headline: on 300 planted dropped terms in the problems with hand-chosen limits, those limits caught 184
(61 %), fewer than the same number of limits drawn at random (75 %, same 300); every parameter to zero caught 294
(98 %). Over all 370 errors, zeros caught 361 (97.6 %) and adding infinities 362, with no false alarm on 725
correct answers. Units caught none: a dropped term has the sum's dimensions. All seven real model errors from
studies 3, 4 and 6 passed the hand-chosen limits or had none; every parameter to zero caught all seven. Five of
six hypotheses supported; infinite limits added only 0.3 points (H6).

Corrections: an independent audit after the first write-up found three defects in study 7 and one in the study 8
post-hoc rule that changed reported numbers (350 errors became 370, units 2 % became 0 %, hand-chosen limits 173 of
283 became 184 of 300, the convergence rule's cost 13 became 0) and four in `gvr.limits` (fixed in 0.5.1). No
verdict changed. See the corrections in PREREG7.md and PREREG8.md and ledger rows 25 to 33 in docs/FINDINGS.md.

Study 6 headline: on generated problems that could not be recalled, the error rate was no higher than
on textbook ones: 2 of 216 answers wrong (0.9 %; Studies 3 to 5 had 6 of 806, Fisher p = 0.68), both
from one Haiku run, which dropped the L-shape's sideways offset from its centre of mass. Units and
limits passed both: the two pre-registered limits (second rod's mass or length to zero) are exactly the
ones in which the dropped term vanishes. Examples, full-domain tests and majority vote caught both, with
no false alarms on 214 correct answers. H1 not supported, H2 to H5 untested, H6 supported only on its
point estimate (one-sided Fisher p = 0.64).

Study 5 headline: with the dangerous regimes named in the prompt, six model runs wrote 174 functions and
none was wrong; every model used the standard numerical remedies. With definitions only (5b), 1 of 116
was wrong: a great-circle distance correct on ordinary inputs and wrong on 8.7 % of the domain (nearly
coincident points), which worked examples, typical tests, a symmetry relation and sanity checks all
passed and only full-domain tests, edge points and a majority vote caught. Opus, and Sonnet unprompted
in 5b, handled a zero of log(sinh x) inside the domain that the design itself had missed; the
"careful" reference implementation fails there.

Studies 3 and 4 headline: four models answered 86 derivations blind (10 runs, 516 answers).
Five were wrong, all from Haiku (1.5 %; Sonnet and Opus 0 of 86 each). Every real error was
global: wrong at 99.9 to 100 % of the domain, so one worked example caught all five, units one
of five, and a limiting case none of the two it could test. Two independent runs made the same
error, which any-disagreement consensus still caught only because the other four runs were right.
With fewer than 10 errors, the pre-registered hypotheses on detection were not testable.

Optimisation headline (post hoc, six error classes): with a reference, full-domain random testing
alone is the best false-alarm-free portfolio (mean detection 80 %, a quarter of the cost of running
every check); adding measured data lifts it to 96 % at 2 false alarms in 14. Without a reference the
best false-alarm-free portfolio is units alone (17 %); allowing up to 15 % false alarms, units, data and
consensus reach 66 %. A majority vote across runs caught all five real model errors with no false
alarms, where any-disagreement consensus flagged 19 correct answers. Checks are too correlated for the classical
cost/probability ordering to be optimal, so `gvr.cascade` also fits the order to observed catches.

Study 2 headline: on 73 structured errors, units, worked examples and in-regime tests
together caught 11 %; adding one check with a different source of truth raised that to
96 %. Checks sharing a source missed almost the same errors (phi 0.72 to 1.00).

Study 1 headline: units caught 67 %; two worked examples per formula caught 100 %, as did
simulation on the 138 errors it could test; fusing added nothing against random edits.
Three of five predictions failed. Fusion's value shows on structured errors (true only on
part of the domain, implementation errors, shared misconceptions), demonstrated by the
prototype's hand-built cases.
