# Fused oracles: cross-checking code, mathematics and physics

A fused oracle judges a claim with several checks, each drawing its truth from a different source: computer
algebra, random evaluation, dimensional analysis, an independent implementation, limiting cases, and
simulation or measurement. This folder holds the ten pre-registered studies behind the paper
*Fused Oracles: Cross-Checking Code, Mathematics and Physics*
([Markdown](../../../papers/fused-oracle-paper.md), [PDF](../../../papers/fused-oracle-paper.pdf)), with every
problem, prompt, model answer, script and result needed to reproduce them.

**The thesis:** fusing checks raises confidence only when they fail independently, so the design rule is about
sources, not counts. Checks that share a source of truth miss the same errors.

## Results at a glance

| Study | Question | Data | Headline |
|---|---|---|---|
| 1 | Which checks catch random errors? | 212 single-edit errors in 20 mechanics formulas | Two worked examples caught all 212; units caught 67 %; fusing added nothing. Three of five predictions failed. |
| 2 | Which catch structured errors? | 73 structured errors in three generated classes | Units, examples and in-regime tests together caught 11 %; one check with a different source raised that to 96 %. Checks sharing a source missed almost the same errors (phi 0.72 to 1.00). |
| 3, 4 | What errors do real models make? | 86 verified derivations, 4 models, 516 blind answers | 5 wrong, all from Haiku, all wrong across the whole domain; one worked example caught every one. |
| Optimisation | Cheapest check portfolio (post hoc) | Six error classes | With a reference, full-domain random testing alone is the best false-alarm-free choice (80 % mean detection, a quarter of the cost). Majority vote beat any-disagreement consensus (0 against 19 false alarms). |
| 5, 5b | Numerical code with traps | 29 functions with cancellation, overflow, near-degenerate cases | 0 wrong in 174 with the regimes stated; 1 in 116 from definitions only, right on ordinary inputs and wrong on 8.7 % of the domain, caught only by full-domain tests, edge points and majority vote. |
| 6 | Problems no one has seen | 36 generated composite-body problems, 216 answers | 2 wrong (0.9 %), no more than on textbook problems. Both dropped a term that vanished in every limit the study had chosen, so the limit check passed them. |
| 7 | Which limits catch a dropped term? | 370 planted term omissions in 122 verified references | Hand-chosen limits caught 61 % (184 of 300), fewer than the same number drawn at random (75 %); every parameter to zero caught 98 % (294 of 300), with no false alarm on 725 correct answers. Units caught none. |
| 8 | The same, without a reference | Blind checker models supply 374 reduced answers | Opus's answers caught 361 of 370 (97.6 %) and all 7 real errors; 18 of 725 correct answers flagged, every one from a correct but slowly converging limit. |
| 9 | Does a second extreme fix slow convergence? | 3,000 fresh synthetic formulas | For power laws, false alarms fell from 331 to 9 in 1,000, at the cost of 4.5 % (3.3–6.0) of constant-factor errors; with logarithms it removed no false alarm and let 9 % through. Four of its six hypotheses follow from the generator's ranges, so its empirical content is that cost. |
| 10 | Do checker models share the generator's mistakes? | 120 exact-answer items, 8 runs of Haiku, Sonnet and Opus | Every returned answer set was right on all 120; one error came from a replacement run. All five hypotheses untestable. The answer key had been readable during the runs. |
| 10b | The same, harder, key off disk | 48-item pilot, then 120 hardest-level items, 8 runs | One error in 960 answers (Opus, 359 of 360). Haiku answered UNKNOWN to everything, Sonnet to 111 of 120. Untestable again; key access ruled out as the cause of Study 10's perfect runs. |
| Robustness | Do 7 to 9 survive scrutiny? | Two independent audits, sensitivity runs, property tests | The audits found fourteen bugs (all fixed; no verdict changed). Varying extreme, tolerance, draws and seed left Study 7's stated and zero-limit results and Study 8's detection intact; Study 8's false alarms ranged from 6 to 42 of 725. The runs did not cover Study 7's random comparison, Haiku, or Study 9. |

Across all twelve studies: 70 pre-registered predictions and hypotheses, 26 supported, 14 not, and 30 untestable
because the models made too few errors. Twenty-three errors in the studies' own checking code were caught and
corrected, none changing a verdict; fourteen of them were found by two independent audits after the first
write-up (ledger rows 16 to 38 in [`docs/FINDINGS.md`](../../docs/FINDINGS.md)).

## What it means for an oracle

1. **Draw each check from a different source.** Several checks from one source count as one.
2. **Test the whole domain, away from round numbers.** Round example values are degenerate points, and
   regime errors live where ordinary inputs never go.
3. **Take every parameter to zero; do not pick limits by hand.** A chosen limit removes the part a problem adds,
   which is where its errors are. The known answers can come from a model as well as from a reference.
4. **Watch convergence.** A right leading behaviour can fail a numerical limit check if it converges slowly;
   a logarithmic limit needs its constant term.
5. **Without a reference, vote by majority**, never flag any disagreement.
6. **Distrust the checker as much as the answer**, and have someone without your assumptions audit it.
7. **A model checker that may abstain mostly abstains.** On exact-answer questions with UNKNOWN allowed, the
   models gave 2 confident wrong answers in about 1,900 (Studies 10, 10b): Opus worked them out, Haiku and Sonnet
   declined. Count an abstention as no check, not a pass; the shared misconceptions seen in Studies 3, 4 and 8
   came from physics derivations, so that is where they need measuring.
8. **Keep the answer key off disk while models answer**, and register its hash first.

## In the toolkit

- [`gvr.cascade`](../../gvr/cascade.py) (0.4.0): cost-ordered check cascades that record each check's source of
  truth, warn when fewer than two sources are present, and fit their order to observed catches.
- [`gvr.limits`](../../gvr/limits.py) (0.5.2): mechanical limit checks. Every parameter to zero by default; known
  answers from a reference or from the reduced problems; unknown limits reported as unchecked, never passed;
  optional second-extreme confirmation (off by default, with its measured trade-off documented).
  `validate_gvr_limits.py` reproduces Study 7 through the released module.

## Corrections

Every correction is logged in the study's pre-registration file and in the ledger. The independent audit of
Studies 7 and 8 changed these reported numbers: 350 planted errors became 370 (a term had been dropped from every
copy of a repeated sum); units' 2 % became 0 % (an error that collapsed to 0 had counted as a catch); hand-chosen
limits' 173 of 283 became 184 of 300 (two limits on a constraint boundary had never been evaluated); and the
post-hoc convergence rule's cost of 13 catches became 0. Four further bugs were fixed in `gvr.limits` 0.5.1.
A second audit, of Study 9, the sensitivity runs and the tests, found three more bugs in `gvr.limits`'s
confirmation option (an overflow that passed a wrong answer, an unvalidated `shrink`, zero-expected points never
re-checked; fixed in 0.5.2), Study 9's missing pre-registered intervals (now computed: H3's and H6's include their
thresholds), and six kinds of bug the tests could not see (14 planted bugs now each fail the suite). None
changed a published number.

## Reproduce

Run from this folder (needs `sympy`, `scipy`, `numpy`, `mpmath`; Studies 8 and 9 and the validation also need
the toolkit, found through `GVR_PATH=../..`):

```bash
python fused_oracle.py                                   # prototype
python mutation_study.py                                 # study 1
python study2.py && python correlation.py                # study 2
python verify3.py && python study3.py answers3/*.json    # study 3
PROBLEMS=problems4 OUT=study4 python study3.py answers4/*.json                          # study 4
python optimize.py && python followups.py               # optimisation (post hoc)
python verify5.py && python study5.py study5 runs5/*.py && python study5.py study5b runs5b/*.py   # studies 5, 5b
python verify6.py && PROBLEMS=problems6 OUT=study6 python study3.py answers6/*.json && python analysis6.py
python study7.py                                         # study 7
GVR_PATH=../.. python study8.py && GVR_PATH=../.. python posthoc8.py                    # study 8
GVR_PATH=../.. python study9.py                         # study 9
python study10b_items.py truth pilot && python analysis10b.py pilot    # study 10b pilot
python study10b_items.py truth main && python analysis10b.py main      # study 10b
GVR_PATH=../.. PYTHONPATH=. python sensitivity78.py     # robustness
PYTHONPATH=. python validate_gvr_limits.py               # gvr.limits against study 7
```

Re-running Studies 7, 8, 9 and 10b from the committed files reproduces their results files exactly. Study 10 cannot
be re-scored from the repository: only two of its runs' answer sets were stored verbatim (`answers10_raw/`).

## Files

| Study | Pre-registration | Problems and references | Model input and output | Scoring and analysis |
|---|---|---|---|---|
| 1 | `PREDICTIONS.md` | in `mutation_study.py` | (none: planted errors) | `fused_oracle.py`, `mutation_study.py` |
| 2 | `PREREG2.md` | in `study2.py` | (none) | `study2.py`, `correlation.py` (post hoc) |
| 3, 4 | `PREREG3.md`, `PREREG4.md` | `problems3.py`, `problems4.py`, `verify3.py`, `verify4.py` | `agent_prompt3.txt`, `agent_prompt4.txt`, `answers3/`, `answers4/` | `study3.py` (shared harness), `selftest/` |
| Optimisation | (post hoc) | | | `optimize.py`, `followups.py` |
| 5, 5b | `PREREG5.md`, `PREREG5B.md` | `problems5.py`, `verify5.py` | `agent_prompt5.txt`, `agent_prompt5b.txt`, `runs5/`, `runs5b/` | `study5.py`, `sandbox5.py`, `selftest5/`, `posthoc5_zero.py` |
| 6 | `PREREG6.md` | `problems6.py`, `verify6.py` | `agent_prompt6.txt`, `answers6/` | `study3.py`, `analysis6.py`, `selftest6/` |
| 7 | `PREREG7.md` | references of studies 3, 4, 6 | (none: planted errors) | `study7.py` |
| 8 | `PREREG8.md` | `study8_items.json`, `make_prompts8.py` | `prompts8/`, `checkers8/` | `study8.py`, `posthoc8.py` (post hoc) |
| 9 | `PREREG9.md` | generated in `study9.py` (seed 9) | (none) | `study9.py` |
| 10 | `PREREG10.md` | `study10_items.py`, `study10_items.json` | `prompts10/`, `answers10_raw/` | `analysis10.py` |
| 10b | `PREREG10B.md` | `study10b_items.py` (answers written only after the runs) | `prompts10b/`, `answers10b/` | `analysis10b.py` |
| Robustness | (post hoc) | | | `sensitivity78.py`, `validate_gvr_limits.py`, `../../tests/test_limits_properties.py` |

Each scoring script writes `*_results.json` (summary and hypothesis verdicts) and, where there are rows,
`*_rows.json` (one row per answer, error or item).
