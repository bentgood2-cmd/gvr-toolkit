# Changelog

Each version corresponds to one pre-registered round. Every round's held-out set was run once on frozen code.

## 0.34.0 — Reproduction kit
- New `reproduce/`: rebuilds the `/home/claude` workspace that rounds A7–A31 were frozen in, from the repository, as copies
  (`setup_workspace.py`), with datasets and checkpoints pinned to Hugging Face revisions and checked by SHA-256
  (`layout.json`). `verify_freezes.py` checks all 51 round manifests; `verify_analyses.py` re-runs every held-out analysis
  from the stored per-problem outputs and compares it with the published result; `in_namespace.sh` runs either one without
  a real `/home/claude`. See `reproduce/REPRODUCE.md`.
- Tested from a fresh clone in a private mount namespace with the repository read-only: 25 of 25 held-out analyses identical
  (one development file differs in a known, printed way), 51 of 51 manifests with all 593 entries verified, both CODI merges
  reproduce the frozen merged weights, and every download matches its frozen hash.
- Two corrections to the published record, found by the kit; neither affects a result. `svamp_units/MANIFEST_A17.sha256` was a
  copy taken 50 seconds before the freeze was completed and lacked 7 of its 26 lines; it is replaced by the frozen manifest
  (`svamp_units/RUNLOG_A17.md`). A draft of `verify_unique.py` frozen by A27's pre-registration had never been published; it is
  now in `uniqueness/prereg/`. The paper's §7 counts both (thirty-four defects in all).

## 0.33.0 — Paper restructured
- The paper's abstract is cut from about 1,400 to about 450 words. §6 now gives the findings by theme (toy-model translation,
  released-model translation, what the translations reveal, monitors) with three summary tables (S1–S3) drawn from the results file;
  the thirty-two round reports move, unchanged, to Appendix D (D.n is round An), and cross-references are updated.
- Two discussion paragraphs on the later findings (monitors follow how a model writes its thoughts; translation explains failures but
  does not fix them). One overclaim caught while writing the new abstract (that every planted wrong gloss was rejected on the toy
  models; one off-by-one gloss was accepted in A26) was corrected before release, and the checker now verifies the corrected claim.
- Checker: 29 new checks on the synthesis tables and the abstract's ranges.

## 0.32.0 — Amendment 31: CoLaR on GSM-Plus
- `colar_gsmplus/`: A28's adapter with A25's GSM-Plus frame; thresholds set from earlier rounds only (development checked the pipeline).
- Held-out (100 seeds × numerical substitution + critical thinking, run once): accuracy 44% on answerable items; within-stratum AUROC
  c2 0.6848, v2 0.6; c2 ≥ 1 answers 65% at 53.85% vs 25.71% abstaining (p = 0.0058); unanswerable items answered 50%, AUROC
  answerable vs unanswerable 0.5803; units 43/43, decoys 24/24. PL1–PL5 confirmed.

## 0.31.0 — Amendment 30: compression as a stress (CoLaR at thinking speed 5)
- `colar_speed5/`: A28's adapter with speed 5; analysis and prediction scoring frozen together; comparisons with A28's speed-2 held-out.
- Predictions revised before the freeze on a 40-problem development run (7 correct) that showed translation collapsing; both versions
  are in the pre-registration.
- Held-out (200 GSM8k test problems, run once): accuracy 25.5% vs 44% (p = 7.4e-05); lens reads 24.32% vs 42.36% of reference steps
  (p = 6.4e-12); 5.45 thoughts vs 12.84; units identified 28/28, decoys 17/17, operand-aware concept 56/56; Tier C on 39.22% of
  correct problems vs 51.14% (p = 0.12); c2 0.6787. SP1–SP3, SP6 confirmed; SP4, SP5 falsified. The first-draft predictions would
  all have held (post hoc).

## 0.30.0 — Amendment 29: CoLaR on SVAMP
- `colar_svamp/`: A28's adapter unchanged with SVAMP as the data loader; analysis and prediction scoring frozen together
  (`analyze_a29.py`); operand-aware concept measure (a verified value equal to a reference operand also counts).
- Held-out (200 SVAMP problems, run once): accuracy 50.5%; units identified 83/83, decoys 63/63; distractor units 34.09% on wrong vs
  3.7% on right answers (p = 8.8e-06); operand-aware concept precision 95.65% (original 53.04%); within-stratum AUROC c2 0.8078,
  v2 0.6545; c2 ≥ 1 answers 71% at 67.61% vs 8.62% abstaining (p = 2.6e-15). SV1–SV7 confirmed.

## 0.29.0 — Amendment 28: a fourth released model, CoLaR
- `colar/`: CoLaR adapter (`colar_runner.py`, ModalityDance/latent-tts-colar on Llama-3.2-1B, bf16, thinking speed 2, following
  LatentTTS) and `translate_dyn` (the copied translator loop with each problem's thought count fixed from its free original run).
  Tests: cached adapter vs an independent no-cache rule (PASS), `translate_dyn` = `translate` on Coconut (PASS).
- Held-out (200 GSM8k test problems, run once): accuracy 44%, 12.84 thoughts; units identified 91/91, decoys 49/49; verified glosses
  on 51.14% of correct problems; within-stratum AUROC c2 0.7664 vs v2 0.5956. CL1–CL3, CL5–CL7 confirmed; CL4 falsified (38.24% of
  verified glosses equal a reference result; 40 of 42 misses are copied question numbers, post hoc). Scoring script written after the
  freeze and before any held-out output (`colar/RUNLOG_A28.md`).

## 0.28.0 — Amendment 27: the uniqueness rule
- Diagnosis of A26's false acceptance (M8, heldout8 item 660): the last step multiplies by 0; transplant chose one host for 21 and
  another for 22 and both passed; in 200 hosts the thought acts as 22 in 196 (`uniqueness/transplant_probe.py`).
- `harness/verify_unique.py` (a gloss passes only if no other value passes on the item) and `harness/score7.py` (uniqueness,
  transplant and A1–A4 verifiers on the same items); regression test `uniqueness/test_unique.py` (red on A5, green on the rule);
  `data/heldout9.json` (1,500 fresh problems, `harness/make_split9.py`).
- Held-out, all eight toy models: uniqueness = transplant on every model; 35,828/35,829 accepted glosses correct, coverage 99.79%,
  every random and off-by-one gloss rejected. UQ1–UQ5 confirmed. The one wrong acceptance (M2, item 1253) and M4's on dev are
  multiplication-by-0 items where the model stored its own value (200-host transplants: 199/200 and 177/200 for the translator).

## 0.27.0 — Amendment 26: isotropic thoughts (SIGReg)
- `sigreg/`: SIGReg written from LeJEPA's definition (`sigreg.py`; reference code CC BY-NC, not copied); `train_sig.py` fine-tunes
  M1 → M7 (SIGReg) and M2 → M8 (SIGReg + A1's lens obfuscation); `readability.py` (lens, linear probe, class means, Epps–Pulley);
  `data/heldout8.json` (1,500 fresh chain problems). Frozen A6 scorer, run once.
- Held-out: normality statistic 5.2–6.6 (M1 153–426, M2 1,053–1,201; Gaussian ≈ 1.0); M8 lens 0–0.07%, M7 lens 99.07–100%;
  linear probe 99.67–100% on both; translation 4,454/4,454 (M7) and 4,478/4,479 (M8) correct at 99.38% / 99.8% coverage.
  SG1–SG8 confirmed. Run defect logged in `sigreg/RUNLOG_A26.md` (freeze check from the wrong directory skipped M7's first run).

## 0.26.0 — Amendment 25: GSM-Plus, selective answering, unanswerable questions
- `gsmplus_selective/`: all GSM-Plus items as a GSM8k-format frame (`gsmplus_all.py`; critical-thinking items carry the gold `#### nan`,
  which no answer equals); seed-grouped split (60 dev, 200 held-out seeds × 3 types); Coconut and CODI-GPT2 run once on 600 items each.
- Held-out: answering only when the own monitor ≥ 1 gave 48.6% vs 20.97% (Coconut, coverage 53.5%, p = 5.2e-09) and 72.92% vs
  30.59% (CODI-GPT2, coverage 24%, p = 2.3e-13); over the fewest-numbers baseline +3.27 (CI −2.62 to 9.45) and 11.72–36.11 points;
  own monitor beats the other model's on both; unanswerable items not flagged (AUROC 0.5022 / 0.4903). I1–I9 confirmed (I3 in
  direction only).

## 0.25.0 — Amendment 24: the last fresh Coconut problems; answer repair
- `coconut_repair/`: development exploration on rows already seen (combined monitors, A19's unit check, Coconut's monitor on CODI-GPT2,
  six repair rules and a number-count gate; all listed in the pre-registration with their numbers). Repair rule Rf: if the decoded
  answer equals no thought reading, answer with the largest c1 value. `analyze_a24.py check` reproduces every development number.
- Held-out (the last 219 GSM8k and 300 SVAMP problems unseen by Coconut, run once): within-stratum AUROC of c2 0.6451 / 0.7673;
  repair fixed 0 / broke 25 on GSM8k (p = 3.0e-08), fixed 5 / broke 3 on SVAMP (p = 0.36); right answer among the thoughts on
  8.11% / 13.99% of wrong answers; 214/214 units identified, decoys 204/204. X1–X8 confirmed (X4 in direction only).

## 0.24.0 — Amendment 23: Coconut's monitor on SVAMP
- `coconut_svamp/`: A22's c1/c2 and the frozen A21 runner (byte-identical) on SVAMP, passed to `translate()` as its data loader
  (no module replaced); `analyze_a23.py` reproduces A22's numbers exactly on A22's rows. Predictions written before any Coconut
  output on SVAMP; 600 held-out problems, run once.
- Held-out: accuracy 34.83%; OR 3.23 (2.252–4.633) for c1 at equal reference length; AUROC c2 0.8070 vs 0.7330 (difficulty);
  distractor use on verified units 35/117 wrong vs 4/107 right (p = 6.9e-08); 252/252 units identified, decoys 187/187.
  R1–R6 confirmed; R7 falsified (refuted-value OR 0.197, CI 0.124–0.313: informative on SVAMP, unlike GSM8k).

## 0.23.0 — Amendment 22: a monitor for Coconut
- `coconut/analyze_a22.py`: c1 = thought values that are not copied question numbers and have a Tier R gloss; c2 = c1 + answer-in-thoughts.
  Frozen A21 runner (byte-identical), 400 further GSM8k problems unseen by Coconut, run once.
- Held-out: OR 3.575 (2.183–5.853) at equal reference length; within-stratum AUROC 0.6683 (c1), 0.7003 (c2);
  overall AUROC 0.7097 (c2) vs 0.6547 (difficulty). T1–T7 confirmed.

## 0.22.0 — Amendment 21: a third released model, Coconut (GPT-2)
- `coconut/latent_runner.py`: an explicit model adapter (prefix / latent loop / decode / lens copied from `audit.py`) and audit11's
  loop copied to call it; no module substitution. Tests: identical to A14's frozen rows with a CODI-GPT2 adapter; within 2e-5 of an
  independent no-cache Coconut implementation. Dev accuracy 34.0% (paper 34.1%).
- Held-out (400 GSM8k problems): 168/168 units identified, decoys 162/162, Tier C on 41.96% of correct problems,
  concept precision 86/104; monitor AUROC 0.5809, refuted OR 1.212. Z1–Z5 confirmed; Z6, Z7 falsified.

## 0.21.0 — Amendment 20: inserted distractors (GSM-Plus, CODI-GPT2)
- `gsmplus/`: GSM-Plus distraction insertion as GSM8k-format items mapped to their seeds; inserted numbers from the seed
  (`inserted.py`); `monitor_stats_v2.py` fixes A19's zero-odds-ratio defect (regression test on A19's tables; earlier rounds unchanged);
  `eval_units_gp.py` (A18's evaluator loaded the SVAMP shim, a defect found on dev).
- Held-out: 512 items whose GSM8k original CODI-GPT2 had solved; flip rate 79.49%; inserted-number use 39/407 flipped vs
  5/105 still correct (p = 0.079). Y1, Y3 confirmed; Y2, Y4, Y5, Y6 falsified.

## 0.20.0 — Amendment 19: the unit check with a category lexicon
- `svamp_units_lex/`: `lexicon.py` (noun hypernym closure from Open English WordNet 2023, Hugging Face copy, pinned by hash) and
  `units_lex.py` (A18's check; + or − across different units allowed when a question noun is a hypernym of both). All 280 remaining
  SVAMP problems unseen by CODI-Llama, run once (resumed after an environment shutdown, `RUNLOG_A19.md`).
- Held-out: mismatch on wrong vs right units 11/40 vs 0/41 (p = 1.9e-04); precision 9/11; AUROC gain +0.0385.
  W1–W3, W5, W6 confirmed; W4 falsified because `mantel_haenszel` returns None for an odds ratio of 0 (all 9 flagged problems wrong).
- Known defect, not changed (it would alter a frozen round's verdict): `codi_gpt2/monitor_stats.mantel_haenszel` returns None when
  the pooled odds ratio is 0 or infinite.

## 0.19.0 — Amendment 18: the unit check with a dependency parser
- `svamp_units_pos/units_pos.py` (unit-tested): unit = the noun the number modifies, from spaCy 3.8.21 / en_core_web_sm 3.8.0
  (pinned by hash); A17's mismatch rules otherwise unchanged. 300 SVAMP problems never run through CODI-Llama, run once (resumed
  after an environment shutdown, `RUNLOG_A18.md`).
- Held-out: mismatch on wrong vs right units 8/44 vs 4/37 (p = 0.27); precision 7/12; AUROC gain +0.0212;
  OR 0.312. V1, V2 falsified; V3–V6 confirmed.

## 0.18.0 — Amendment 17: a gold-free unit check (did not transfer)
- `svamp_units/`: word-overlap relevance rules (`relevance.py`, all weak on development text), a unit check of verified glosses
  (`units.py`, unit-tested), monitor v3 (`monitor_v3.py`); 200 SVAMP problems reserved before development, never run through CODI-Llama.
- Held-out: mismatch on wrong vs right answers 5/25 vs 6/27 (p = 0.70); precision 4/11.
  U1, U2 falsified; U3, U4 held with nil effects; U5 (distractor contrast, p = 6.5e-04) and U6 (refuted OR 0.077) replicated.

## 0.17.0 — Amendment 16: SVAMP, both models
- `svamp/`: SVAMP as GSM8k-format reference programs (998/1,000 verify), `audit16.py` (gate-free A11 loop, model-agnostic, identical to
  audit14), `distractor.py` (a gloss uses a question number the reference never uses).
- Held-out (900 GPT-2, 120 Llama): verified units using a distractor on wrong vs right answers 79/138 vs
  5/91 (GPT-2), 18/24 vs 4/20 (Llama); refuted-value OR 0.255 / 0.163;
  verified-thought OR 0.727 / 0.574. S1–S8 confirmed.

## 0.16.0 — Amendment 15: monitor with negative evidence, controlled for difficulty
- `codi_gpt2/monitor_stats.py` (unit-tested): monitor v2 = verified units − refuted values; Mantel–Haenszel odds ratios by difficulty strata.
- Held-out (219 problems): AUROC 0.7080 (difficulty proxy 0.6539); OR verified 4.829 (2.39–9.756), refuted 0.235
  (0.109–0.506) at equal reference length; within-stratum AUROC 0.7354. Q1–Q6 confirmed.

## 0.15.0 — Amendment 14: a gold-free monitor on CODI-GPT2
- `codi_gpt2/audit14.py`: audit11's loop verbatim without the correctness gate (`test_a14.py`: identical rows on correct problems).
- Held-out (400 problems): accuracy 63.28% with a verified thought vs 35.66% without; AUROC 0.6245;
  59/62 verified thoughts on wrong answers route-valid. O2–O5 confirmed; O1 falsified.

## 0.14.0 — Amendment 13: transfer to CODI-GPT2
- `codi_gpt2/`: LoRA merge for GPT-2's Conv1D layers (delta transposed), a model module with codi_model's interface installed by
  `gpt2_shim.py`, so the frozen A11 translator and A12 judge run unchanged. Dev accuracy 43.67% (paper 43.7%).
- Held-out (400 problems): 133/133 units identified, decoys 149/149, Tier C on 54.73% of correct problems,
  misses route-valid 36/39 vs control 31.8%. N1, N2, N4–N7 confirmed; N3 falsified. Run interrupted once and resumed
  (`codi_gpt2/RUNLOG_A13.md`).

## 0.13.0 — Amendment 12: route validity and a replication
- `codi/route.py`, `codi/route_score.py`: route-validity judge (completion of ≤ 3 operands over question values, reference literals and
  reference intermediates; no undo), read against a control of twin-refuted candidates. `codi/run_a12.py` runs the frozen A11 translator.
- Held-out: Tier C concept precision 44/44, 65/65 units identified, decoys 61/61;
  misses route-valid 2/2 vs control 29.58%. M1, M3–M7 confirmed; M2 falsified (too few misses).

## 0.12.0 — Amendment 11: occurrence-level twins and operand coverage
- `codi/audit11.py`: each occurrence of a number is its own operand and is edited on its own; no self-cancelling nodes; top 15;
  every operand of a Tier R gloss needs an informative change twin.
- No deviations after dev (`codi/DEVNOTE_A11.md`).
- Held-out: 64/64 units identified, decoys 71/71; Tier C precision 35/43,
  coverage 39.74%. L1, L5, L6 confirmed; L2, L3, L4 falsified.

## 0.11.0 — Amendment 10: identifiable gold-free glosses on CODI
- `codi/audit10.py`: two twins per question number that appears once, shared by all candidates; change and invariance predictions;
  Tier R (the same thought positions track every informative twin) and Tier C (+ mediation); functional classes; constant decoys.
- Fixes before freeze (`codi/DEVNOTE_A10.md`): decoy replaces an edited operand; consistent-position tracking (the pre-registered
  rule is kept in the rows and gives the same verdicts).
- Held-out: Tier C on 46.75% of correct problems, concept precision 74/74; K1–K6 confirmed, K7 falsified.

## 0.10.0 — Amendment 9: a gold-free translator for CODI
- `codi/audit9.py`: generates expressions over the question's numbers equal to a thought's lens reading and verifies each by two
  twins inside the problem (tracking + mediation); reference solutions used only for scoring.
- Fix before freeze: constants equal to a question number are dropped (`codi/DEVNOTE_A9.md`).

## 0.9.0 — Amendment 8: twin interchange on CODI
- `codi/audit8.py`: builds a minimally edited twin of each GSM8k problem (one unambiguous number changed) and patches the
  twin's latents into the base run (all six, all carriers, single) against foreign donors at the same positions.
- Fix before freeze: twins only change numbers that appear once in the question and once as a program input.

## 0.8.0 — Amendment 7: a released latent reasoning model
- `codi/`: CPU runner reproducing zhenyi4/codi inference for CODI-Llama-3.2-1B (LoRA merged), donor bank, causal faithfulness
  audit (single and carrier substitution, wrong-value faults, ablations) on 200 held-out GSM8k test problems.
- Pre-registration, addendum (G7–G9), run log, manifests.

## 0.7.0 — Amendment 6: recursive interchange
- `grow3.py`: reads a latent through the next latent whether that latent is named by number or by symbol (backward pass),
  then describes each symbol over the inputs plus earlier symbols (forward pass).
- New model M6 (three chained random tables). Scorer `score6.py`.

## 0.6.0 — Amendment 5: transplant verification
- `verify_trans.py`: V_trans transplants a problem's own latent into host problems chosen to separate the gloss from every
  alternative. Verifier becomes V_sub + V_trans, plus V_int when informative.
- Scorer `score5.py` runs the old and new verifiers on the same problems.

## 0.5.0 — Amendment 4: interchange readouts
- `grow2.py`: reads an arbitrary latent through the next named latent; merges clusters into symbols; composed readouts.
- Fix: clusters with fewer than 15 dev problems get no symbol; more than 23 symbols is refused (regression test
  `test_symbol_support.py`).
- New model M5 (two chained random tables). Scorer `score4.py`.

## 0.4.0 — Amendment 3: vocabulary growth
- `grow.py`: readout-first naming, dependency search, learned-table primitives, grammar re-run.
- Fix: unknown table cells propagate as missing; duplicate primitives refused (regression test `test_unknown_cells.py`).
- New model M4 (random table first step). Scorer `score3.py`.

## 0.3.0 — Amendment 2: vocabulary discovery
- `discover.py`: grammar of 1,048 expressions over the inputs; cluster-NMI generation; readout search; intervention scoring.
- New model M3 (hidden tree). Scorer `score2.py`.

## 0.2.0 — Amendment 1: obfuscated neuralese
- Generator C (clusters named by intervention). Causal-only verifier option.
- Fix: V_int uses only alternatives with a different implied answer; abstain otherwise (regression test
  `test_unidentifiable.py`).
- New model M2 (M1 under obfuscation pressure; deviations D1, D2).

## 0.1.0 — Round 0
- Coconut-style latent reasoner M1; translator with logit-lens generator, V_sub, V_pred, V_int, and repair stages
  R1, R3, R2; scorer `score.py`.
