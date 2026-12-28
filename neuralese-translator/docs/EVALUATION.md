# Evaluation

Thirty-two rounds (A0–A31), each pre-registered before its code existed, frozen by SHA-256, and scored once on a fresh held-out set:
1,500 synthetic problems in A0–A6; 200 and 5 × 150 GSM8k test problems (disjoint) in A7–A12 on CODI-Llama; 400 GSM8k test problems each in A13 and A14, and the remaining 219 in A15, on CODI-GPT2; in A16, 900 SVAMP problems on CODI-GPT2 and 120 of them on CODI-Llama; in A17, A18 and A19, 200, 300 and the last 280 SVAMP problems on CODI-Llama; in A20, 512 GSM-Plus distraction-insertion items on CODI-GPT2; in A21 and A22, 400 and 400 further GSM8k test problems on Coconut (GPT-2); in A23, 600 SVAMP problems on Coconut; in A24, the last 219 GSM8k test and 300 SVAMP problems unseen by Coconut; in A25, 600 GSM-Plus items (200 seeds × numerical substitution, problem understanding, critical thinking) on Coconut and CODI-GPT2; in A26, 1,500 fresh chain problems (`data/heldout8.json`) on two SIGReg-trained toy models; in A27, 1,500 fresh problems (`data/heldout9.json`) on all eight toy models; in A28, 200 GSM8k test problems on CoLaR; in A29, 200 SVAMP problems on CoLaR; in A30, 200 GSM8k test problems on CoLaR at thinking speed 5; in A31, 200 GSM-Plus items (100 seeds × numerical substitution, critical thinking) on CoLaR. All predictions with their observed values are in Appendix A of the paper; every verdict is computed from
the raw results by `papers/neuralese-translator/compute_results.py`.

**Headline.** <!-- HEADLINE:BEGIN -->
With the final verifier, 17,875 of 17,875 accepted glosses on four models were correct, every planted wrong gloss was rejected, and 0–0.47% of correct glosses were rejected. On a chain of three arbitrary random tables (M6), recursive interchange read every latent and translation reached 100% precision at 99.93% coverage. On the released CODI-Llama-3.2-1B (GSM8k), thoughts read a reference intermediate in 88.62% of correctly answered problems, but 0 of 329 such readings passed causal verification when one thought was swapped and 9.12% when every thought showing the value was swapped. Patching latents from a minimally edited twin of the same problem instead reached the predicted answer for 78.49% of readings (all carriers) and 21.51% (one thought): CODI uses those values, stores them redundantly, and encodes them in a problem-dependent way. A gold-free translator, verifying each gloss by twins inside its own problem, accepted 36 glosses on 29.21% of correctly answered problems; 87.5% of the scorable ones match a reference solution step under the same edit. Shared twins with invariance tests raised that to 46.75% for causally verified glosses, all 74 scorable ones matching a reference step, with 86.76% identified up to algebraic equivalence. Editing each occurrence of a number separately then identified 64 of 64 gloss units on a fresh set, but only 81.4% of causally verified glosses matched a reference step; every miss we inspected was a valid route the reference does not take. A replication on a fresh set restored reference-step precision to 44/44 with every unit identified; a route-validity judge (false-positive rate 29.58% on refuted candidates) found all 2 of its misses valid, too few to test. Unchanged, the translator transferred to CODI-GPT2: 133/133 units identified, causal glosses on 54.73% of correct problems, and 36 of 39 reference misses route-valid against a control rate of 31.8%. Run on every problem without the gold-answer gate, it became a monitor: answers were right 63.28% of the time when it verified a thought and 35.66% otherwise, and 95.16% of the thoughts it verified on wrong answers were valid partial results. With negative evidence the monitor's AUROC rose to 0.71, and at equal reference-solution length a verified thought multiplied the odds of a correct answer by 4.8 (95% CI 2.4–9.8). On SVAMP, which has distractor numbers, 57.25% of the thoughts verified on CODI-GPT2's wrong answers used a number the question never needed, against 5.49% on right answers (75% against 20% on CODI-Llama). A gold-free unit check for those numbers did not transfer to fresh problems (mismatches on 20% of verified units on wrong answers against 22.22% on right ones). Repaired with a dependency parser, it pointed the right way (18.18% against 10.81%) but flagged too few thoughts to confirm. With a WordNet category lexicon added, on the last fresh set it flagged 27.5% of verified units on wrong answers and 0% on right ones. An inserted irrelevant sentence flipped 79.49% of CODI-GPT2's solved GSM8k problems to wrong answers; its verified thoughts often took up the inserted number, but the signals separated flipped from intact answers only weakly. On a third released model trained by a different method (Coconut), the frozen translator identified 168/168 gloss units and rejected every decoy, but the gold-free monitor did not transfer (AUROC 0.58). A monitor built for Coconut from positive evidence held on fresh problems: at equal solution length an explained thought multiplied the odds of a correct answer by 3.6, and with one lens feature its AUROC was 0.71. Run unchanged on SVAMP, out of distribution, that monitor held (AUROC 0.81 against 0.73 for difficulty), and 29.91% of Coconut's verified thoughts on wrong answers used a needless number, against 3.74% on right ones. On Coconut's last fresh problems the monitor held on both datasets, but answers could not be repaired from the thoughts: the right answer was in a thought on only 8.11% (GSM8k) and 13.99% (SVAMP) of wrong answers, and answering with a verified thought value broke 25 GSM8k answers and fixed 0. On fresh GSM-Plus text, answering only when the monitor found support raised accuracy from 35.75% to 48.6% for Coconut and from 40.75% to 72.92% for CODI-GPT2 (on 24% of items), but neither monitor flagged unanswerable questions. Two toy models whose thoughts were made nearly isotropic with LeJEPA's SIGReg, one also with its lens trained to chance, were translated with 4,454 of 4,454 and 4,478 of 4,479 accepted glosses correct; a linear probe still read their thoughts, so isotropy hides nothing. A26's one false acceptance came from a transplant decided by a single unlucky host; a uniqueness rule removes it, and on all eight toy models it matched the transplant verifier exactly (35,828 of 35,829 accepted glosses correct). The two other scored errors since A26 were thoughts the model left uncomputed because a later multiplication by 0 erased them. A fourth released model, CoLaR, trained by compressing written reasoning into latents, was translated with every gloss unit identified (91/91) and every decoy rejected, and Coconut's monitor transferred to it (within-stratum AUROC 0.77 against 0.60 for CODI's); only 38.24% of its verified glosses matched a reference result, because its thoughts also hold the question's numbers. On SVAMP, CoLaR's verified thoughts on wrong answers used a needless number 34.09% of the time against 3.7% on right ones, so the distractor finding holds on all four released models; an operand-aware concept measure reached 95.65%, and selective answering gave 67.61% accuracy against 8.62% when abstaining. Prompted to compress more reasoning into each thought, CoLaR lost accuracy (25.5% against 44%) and lens readability, but every gloss unit was still identified and every decoy rejected; two predictions revised on a too-small development sample failed. On CoLaR as well, the monitor did not flag unanswerable questions (AUROC 0.58), while selective answering on fresh GSM-Plus text gave 53.85% accuracy against 25.71% when abstaining. 183 of 211 pre-registered predictions held; the 28 falsified ones (P3, P5, H5, J2, J3, J6, K7, L2, L3, L4, M2, N3, O1, U1, U2, V1, V2, W4, Y2, Y4, Y5, Y6, Z6, Z7, R7, CL4, SP4, SP5) are reported as such.
<!-- HEADLINE:END -->

## Rounds

| Round | Pre-registration | Question | Models | Held-out set |
|---|---|---|---|---|
| A0 | `PREREG.md` | Does a GVR translator work on a readable latent model? | M1 | `heldout.json` |
| A1 | `PREREG_AMENDMENT_1.md` | Does it work when the logit lens reads at chance? | M2 (M1 regression) | `heldout2.json` |
| A2 | `PREREG_AMENDMENT_2.md` | Can it discover the vocabulary instead of being given it? | M3, M2 | `heldout3.json` |
| A3 | `PREREG_AMENDMENT_3.md` | Can it grow the vocabulary for a concept outside the grammar? | M4 (M2, M3 regression) | `heldout4.json` |
| A4 | `PREREG_AMENDMENT_4.md` | Can it name a concept that is arbitrary and used arbitrarily? | M5 (M4 regression) | `heldout5.json` |
| A5 | `PREREG_AMENDMENT_5.md` | Does transplant verification close the remaining soundness gaps? | M2–M5 | `heldout6.json` |
| A6 | `PREREG_AMENDMENT_6.md` | Can it read a chain of arbitrary steps? | M6 (M5 regression) | `heldout7.json` |
| A7 | `codi/PREREG_AMENDMENT_7.md` (+ addendum) | On a released latent model, are readable intermediate values causally used? | CODI-Llama-3.2-1B | `codi/splits.json` (GSM8k test) |
| A8 | `codi/PREREG_AMENDMENT_8.md` | Why do single-thought swaps fail: context, redundancy, or bypass? | CODI-Llama-3.2-1B | `codi/splits_a8.json` (GSM8k test) |
| A9 | `codi/PREREG_AMENDMENT_9.md` | Can a translator with no reference solution verify glosses inside the problem? | CODI-Llama-3.2-1B | `codi/splits_a9.json` (GSM8k test) |
| A10 | `codi/PREREG_AMENDMENT_10.md` | Do shared twins with invariance tests make gold-free glosses identifiable? | CODI-Llama-3.2-1B | `codi/splits_a10.json` (GSM8k test) |
| A11 | `codi/PREREG_AMENDMENT_11.md` | Do occurrence-level twins and operand coverage close the remaining ambiguities? | CODI-Llama-3.2-1B | `codi/splits_a11.json` (GSM8k test) |
| A12 | `codi/PREREG_AMENDMENT_12.md` | Are reference misses alternative routes? (route validity with a measured false-positive rate; replication of A11) | CODI-Llama-3.2-1B | `codi/splits_a12.json` (GSM8k test) |
| A13 | `codi_gpt2/PREREG_AMENDMENT_13.md` | Does the frozen translator and route judge transfer to a second released model? | CODI-GPT2 | `codi_gpt2/splits_a13.json` (GSM8k test) |
| A14 | `codi_gpt2/PREREG_AMENDMENT_14.md` | Does the translator, run without the gold gate, monitor correctness? | CODI-GPT2 | `codi_gpt2/splits_a14.json` (GSM8k test) |
| A15 | `codi_gpt2/PREREG_AMENDMENT_15.md` | Does the monitor, with negative evidence, survive a control for difficulty? | CODI-GPT2 | `codi_gpt2/splits_a15.json` (GSM8k test) |
| A16 | `svamp/PREREG_AMENDMENT_16.md` | Does the frozen monitor transfer to SVAMP (distractor numbers), and what do verified thoughts hold on wrong answers? | CODI-GPT2, CODI-Llama-3.2-1B | `svamp/splits_a16.json` (SVAMP) |
| A17 | `svamp_units/PREREG_AMENDMENT_17.md` | Can a gold-free unit check find the distractor numbers? | CODI-Llama-3.2-1B | `svamp_units/splits_a17.json` (SVAMP) |
| A18 | `svamp_units_pos/PREREG_AMENDMENT_18.md` | Does the unit check work with nouns from a dependency parser? | CODI-Llama-3.2-1B | `svamp_units_pos/splits_a18.json` (SVAMP) |
| A19 | `svamp_units_lex/PREREG_AMENDMENT_19.md` | Does a WordNet category lexicon make the unit check work? | CODI-Llama-3.2-1B | `svamp_units_lex/splits_a19.json` (SVAMP) |
| A20 | `gsmplus/PREREG_AMENDMENT_20.md` | What does an inserted distractor sentence do to verified thoughts? | CODI-GPT2 | `gsmplus/splits_a20.json` (GSM-Plus) |
| A21 | `coconut/PREREG_AMENDMENT_21.md` | Do the frozen translator, judge and monitor transfer to a model trained by a different method? | Coconut (GPT-2) | `coconut/splits_a21.json` (GSM8k test) |
| A22 | `coconut/PREREG_AMENDMENT_22.md` | Does a monitor built from positive evidence work on Coconut beyond difficulty? | Coconut (GPT-2) | `coconut/splits_a22.json` (GSM8k test) |
| A23 | `coconut_svamp/PREREG_AMENDMENT_23.md` | Does Coconut's monitor hold out of distribution, and are refuted values uninformative on Coconut regardless of data? | Coconut (GPT-2) | `coconut_svamp/splits_a23.json` (SVAMP) |
| A24 | `coconut_repair/PREREG_AMENDMENT_24.md` | Does Coconut's monitor replicate on both datasets, and can verified thoughts repair wrong answers? | Coconut (GPT-2) | `coconut_repair/splits_a24.json` (GSM8k test, SVAMP) |
| A25 | `gsmplus_selective/PREREG_AMENDMENT_25.md` | Selective answering with each model's monitor on fresh GSM-Plus text; are unanswerable questions flagged? | Coconut, CODI-GPT2 | `gsmplus_selective/splits_a25.json` (GSM-Plus) |
| A26 | `sigreg/PREREG_AMENDMENT_26.md` | Are isotropic thoughts (SIGReg), with or without an obfuscated lens, still translated, and does isotropy hide values from a probe? | M7, M8 (toy) | `data/heldout8.json` |
| A27 | `uniqueness/PREREG_AMENDMENT_27.md` | Does a uniqueness rule remove A26's false acceptance at no cost on all eight toy models? | M1–M8 (toy) | `data/heldout9.json` |
| A28 | `colar/PREREG_AMENDMENT_28.md` | Does the translator work on a fourth released model, trained by compression, and which monitor transfers to it? | CoLaR (Llama-3.2-1B) | `colar/splits_a28.json` (GSM8k test) |
| A29 | `colar_svamp/PREREG_AMENDMENT_29.md` | On SVAMP: does CoLaR use distractors when wrong, does an operand-aware concept measure hold, and does selective answering work? | CoLaR (Llama-3.2-1B) | `colar_svamp/splits_a29.json` (SVAMP) |
| A30 | `colar_speed5/PREREG_AMENDMENT_30.md` | Compression as a stress: does translation stay sound at CoLaR's thinking speed 5? | CoLaR (Llama-3.2-1B) | `colar_speed5/splits_a30.json` (GSM8k test) |
| A31 | `colar_gsmplus/PREREG_AMENDMENT_31.md` | Does CoLaR's monitor flag unanswerable questions, and does selective answering work on fresh GSM-Plus text? | CoLaR (Llama-3.2-1B) | `colar_gsmplus/splits_a31.json` (GSM-Plus) |

## Results by round

<!-- ROUNDS:BEGIN -->
| Round | Model | Coverage | Precision | Wrong glosses caught (random) | Correct glosses rejected | Predictions held |
|---|---|---|---|---|---|---|
| A0 | M1 | 100% (4,500/4,500) | 100% (4,500/4,500) | 98.64% | 0% | 7/9 |
| A1 | M2 | 98.75% (4,417/4,473) | 100% (4,417/4,417) | 100% | 1.25% | 6/6 |
| A2 | M3 | 98.98% (4,454/4,500) | 100% (4,454/4,454) | 100% | 1.02% | 6/6 |
| A3 | M4 | 98.5% (4,344/4,410) | 100% (4,344/4,344) | 100% | 1.47% | 6/6 |
| A4 | M5 | 97.55% (4,372/4,482) | 99.68% (4,358/4,372) | 98.55% | 2.45% | 6/6 |
| A5 | M2 | 99.82% (4,483/4,491) | 100% (4,483/4,483) | 100% | 0.18% | 5/5 |
| A5 | M3 | 100% (4,500/4,500) | 100% (4,500/4,500) | 100% | 0% |  |
| A5 | M4 | 99.53% (4,419/4,440) | 100% (4,419/4,419) | 100% | 0.47% |  |
| A5 | M5 | 99.93% (4,473/4,476) | 100% (4,473/4,473) | 100% | 0.07% |  |
| A6 | M6 | 99.93% (4,488/4,491) | 100% (4,488/4,488) | 100% | 0.07% | 7/7 |
| A26 | M7 | 99.38% (4,454/4,482) | 100% (4,454/4,454) | 100% | 0.85% | 8/8 |
| A26 | M8 | 99.8% (4,479/4,488) | 99.98% (4,478/4,479) | 100% | 0.2% |  |
<!-- ROUNDS:END -->

## A7–A8: the released model

See [`../codi/README.md`](../codi/README.md) and Appendix D.7–D.8 of the paper. Both rounds use each problem's reference solution
as the readout, so they test causal faithfulness of readable values, not translation of unknown content. A7 found that
latents copied from other problems rarely carry their value; A8 found that latents from a minimally edited twin of the
same problem do (78% with every carrier thought swapped), so CODI uses its values but stores them redundantly and encodes
them per problem. A9 removed the reference solutions from the translator: expressions over the question's numbers,
verified by twins inside the problem, gave 36 accepted glosses on 29% of correct problems, 87.5% matching a reference step
under the same edit, with every decoy rejected. A10 shared two twins per question number across all candidates and added
invariance tests: causally verified glosses on 46.75% of correct problems, 74/74 scorable ones matching a reference step,
86.76% identified up to algebraic equivalence.

## Falsified predictions

P3 and P5 (round A0) predicted that verification would raise precision above the logit lens and that repair would raise
coverage. On M1 the lens was already 100% correct, so neither could happen. They stay falsified; round A1 built the model
(M2) on which repair is needed.

H5 (round A8) predicted that at least 90% of correctly answered GSM8k problems would yield a usable twin; 52% did. The
twin results describe the problems where a clean one-number edit exists.

J2, J3 and J6 (round A9): coverage was 29.21% against a predicted 30%; value precision 85.71% against 90% (5 misses, 3
distinct, one problem contributing three orderings of the same sum); mediation given tracking 36.36% against 60%.

K7 (round A10): only 57.76% of candidates tracking every change twin also passed invariance, against 80%. Exploratory:
50 of 124 such candidates matched a reference step under their change edits and still moved when another number was edited.

L2, L3, L4 (round A11): Tier C concept precision 81.4% against 95%, Tier R 80.52% against 90%,
Tier C coverage 39.74% against 40%. The same 15 glosses miss under A10's rule; they are forms of six quantities in five
problems, each (by our post-hoc reading) a step of a correct solution that the reference does not write.

M2 (round A12): the misses' route-validity rate was to be tested against the control's (29.58%) with at least five misses;
the fresh set produced only 2 (both route-valid; p = 0.087), so M2 is falsified for want of data.

N3 (round A13, CODI-GPT2): Tier C concept precision 81.4% against 90%; 96.75% of scorable Tier C glosses were
concept-correct or route-valid, and the M2 retest (N5) was confirmed (36/39 misses route-valid, control 31.8%).

O1 (round A14): the monitor's AUROC was 0.6245 against 0.65; accuracy with a verified thought was 63.28% against
35.66% without (O2 confirmed), and most problems of both kinds have no verified thought.

U1, U2 (round A17): the gold-free unit check flagged 20% of verified units on wrong answers and 22.22% on right ones
(p = 0.70); 4 of 11 flagged units used a real distractor. Its head-noun rule, fitted to development examples, picked
non-nouns on fresh text ("11 trees initially", "10 crackers left"). U3 and U4 held as worded with nil effects.

V1, V2 (round A18): with a dependency parser the check flagged 18.18% of verified units on wrong answers and 10.81% on right ones
(p = 0.27); 7 of 12 flags used a real distractor. Three of the five wrong flags are category sums ("girls + boys" asked about
pupils), the declared blind spot; two are parser errors.

W4 (round A19): falsified by a defect in `monitor_stats.mantel_haenszel`, which returns "undefined" for an odds ratio of 0. All 9
problems with a flagged thought were answered wrongly (exploratory one-sided Fisher p = 5.1e-5); W1–W3, W5, W6 held
(11/40 vs 0/41, p = 1.9e-04; precision 9/11).

Y2, Y4, Y5, Y6 (round A20, GSM-Plus): inserted-number use on flipped vs still-correct items 39/407 vs 5/105
(p = 0.079); 39/44 users flipped (predicted ≥ 90%); refuted-value OR 0.559 (CI to 1.026);
5/8 unit-check flags on flipped items. Y1 (flip rate 79.49%) and Y3 held.

Z6, Z7 (round A21, Coconut): monitor v2 AUROC 0.5809 against 0.60; refuted-value OR 1.212 (CI 0.471–3.115),
because almost every problem, right or wrong, contains a refuted value. Z5 passed but rests mostly on thoughts that hold a question
number itself (34 of 40 missed units).

R7 (round A23, Coconut on SVAMP): refuted-value OR 0.197 (CI 0.124–0.313), against the predicted null. Refuted values sat on
91.82% of wrong answers but 68.42% of right ones, against about 94% of both on GSM8k: A21's null was a property of the data, not
the model. R1–R6 held.

X4 (round A24) is confirmed in direction only: repair fixed 5 SVAMP answers and broke 3 (sign test p = 0.36), so no SVAMP gain is
established. X5 is the firm result: on GSM8k repair broke 25 answers and fixed none.

I3 (round A25) is confirmed in direction only: Coconut's selective accuracy beat the fewest-numbers baseline by 3.27 points
(bootstrap 95% CI −2.62 to 9.45). CODI-GPT2's beat it by 11.72 to 36.11 points.

CL4 (round A28, CoLaR): 38.24% of verified glosses equal a reference result, against ≥ 70%. Post hoc, 40 of the 42 misses hold a
number copied from the question: CoLaR's thoughts compress a written chain that includes operands, and the measure counts results only.

SP4 and SP5 (round A30, CoLaR at speed 5) were revised on a 40-problem development run with 7 correct answers, which showed translation
collapsing. On held-out data translation did not collapse (Tier C on 39.22% of correct problems vs 51.14% at speed 2, p = 0.12) and
c2 still worked (0.6787). The first-draft predictions, recorded in the pre-registration, would all have held.

## Deviations

- **D1 (A1).** The pre-registered entropy-only obfuscation penalty left the true value as the lens's top reading; a rank term was added.
- **D2 (A1).** The penalty at weight 1.0 collapsed the model to chance; weight 0.3, ramped over 1,000 steps.
- **Dev-gold diagnosis (A4).** Dev-set gold labels were inspected to diagnose an extra symbol; the fix does not use gold.
- **Addendum (A7).** After a 30-problem dev audit, predictions G7–G9 and extra measurements were added before any held-out run.
- **Interruption (A7).** The first held-out run was stopped by the environment before writing any result; it was restarted on the same frozen code (`codi/RUNLOG_A7.md`).

Each was recorded in `DEVIATIONS.md` or the paper before the affected held-out run.

## Defects found in our own tooling

Twenty-eight. Twenty-six were fixed on dev data before the affected round's freeze; one (A19's Mantel–Haenszel edge case) was found after its run, and its verdict stands; one (A26) was in a held-out run's command, a freeze check run from the wrong directory that skipped M7's run before any held-out number was seen (`sigreg/RUNLOG_A26.md`). Three more: the transplant verifier accepted a second value when one unlucky host decided (A26's held-out result; repaired by A27's uniqueness rule), and, in A27's development, a cost measurement using the wrong stage's prototypes and a regression test that did not reproduce the defect; both fixed before the freeze. One more in A28: the frozen analysis did not apply the predictions, so a scoring script with the pre-registered thresholds was written and hashed after the freeze and before any held-out output (`colar/RUNLOG_A28.md`). Two more in the published record, found by the reproduction kit (`reproduce/`): the repository's copy of A17's manifest was taken 50 seconds before the freeze was completed and lacked seven of its 26 lines (the 19 it had were identical; the frozen manifest now replaces it, `svamp_units/RUNLOG_A17.md`), and a draft of `verify_unique.py` frozen by A27's pre-registration had not been published (now in `uniqueness/prereg/`). Neither affects a result. Thirty-four in all. The two verifier soundness defects:

1. **False acceptance on unverifiable steps (A1).** Where a later "× 0" erases a step's value, substitution and intervention
   pass for any value; 74 of 74 glosses accepted on M2 dev by the no-repair path were wrong. Fix: informative
   alternatives only, abstain otherwise. Test: `harness/test_unidentifiable.py`.
2. **Item-level ambiguity for symbols (A4).** Two symbols with the same next-step value for a problem cannot be separated on
   that problem. Fixed by the transplant test (A5).

Two in discovery (unknown table cells; an unsupported extra symbol), twelve in the CODI harness and eleven in the earlier harness. The full list is in §7 of
the paper.

## Threats to validity

Toy models (~0.8 M parameters); a single task family; exact ground truth; synthetic faults; one author; obfuscation
trained with gold; a shared development set across rounds; round 0's manifest reports two files changed by Amendment 1.
Details in §9 of the paper and in REPRODUCIBILITY.md.
