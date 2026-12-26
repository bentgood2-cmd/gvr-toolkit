# Amendment 28 — A fourth released model, trained by compression: CoLaR

Written 2026-12-25 UTC, before CoLaR has been run on any problem in `splits_a28.json`'s held-out list.

## Model
CoLaR (Compressed Latent Reasoning), released by ModalityDance as `latent-tts-colar` (MIT per its model card; base model
meta-llama/Llama-3.2-1B-Instruct). It compresses chains of thought into latents: each next input is a small latent head applied to the
last hidden state, scaled to the input-embedding scale, and the model decides when to stop thinking (the language-model head's greedy
token becomes '###'). A third training method after CODI (distillation) and Coconut (curriculum).

## System (frozen)
`colar_runner.py`: `ColarRunner` (bf16, thinking speed 2, prompt and answer extraction as LatentTTS's `infer_llama.py` and `paths.py`;
lens = language-model head applied to the fed latent) and `translate_dyn` (latent_runner.translate, copied, with the original run's
thought count fixed for that problem's twins and patched runs). No module is replaced. Tests: `test_colar_reference.py` (cached adapter
vs an independent no-cache rule, float32: same thought counts and answers, latents within 5.1e-8; PASS) and `test_translate_dyn.py`
(identical rows to latent_runner.translate on Coconut; PASS). Monitors: Coconut's c2 (A22) and CODI's v2 (A15).
Metrics as A21 (`analyze_a28.py`).

## Development
Fidelity on GSM8k test 0–299 (`fidelity_dev.json`): accuracy 124/300 (41.3%), mean 12.69 thoughts, a readable number in 295/300,
reference steps read by the lens 402/950. Translator on test 0–39 (`a28_dev_results.json`): accuracy 12/40; Tier C on 5/12 correct
problems; units identified 9/9; decoys rejected 3/3; Tier C concept precision 3/4; within-stratum AUROC c2 0.6923, v2 0.3526, c1 0.5513;
difficulty 0.6042; reference steps read 59/129. Only the bf16 / speed-2 / latent-lens configuration was run on the translator; the
float32 and speed-5 timings were measured on six problems only.

## Data
Held-out: 200 GSM8k test problems from 300–1318, `random.Random(20270110)`, run once in shards of 10.

## Predictions (held-out)
- **CL1** ≥ 95% of Tier R gloss units identified (correctly answered problems).
- **CL2** Testable constant decoys fail Tier R in ≥ 97%.
- **CL3** Tier C glosses on ≥ 25% of correctly answered problems.
- **CL4** Concept precision of scorable Tier C glosses ≥ 70%.
- **CL5** Coconut's monitor works on CoLaR: within-stratum AUROC of c2 (reference steps) ≥ 0.55.
- **CL6** The positive-evidence monitor beats the negative-evidence one on CoLaR: within-stratum AUROC c2 > v2.
- **CL7** The lens reads ≥ 35% of reference steps.

## Threats (declared)
- One model, one setting (speed 2); bf16 numerics.
- A small development run (40 problems, 12 correct) set the predictions; CL4 rests on few scorable glosses.
- CoLaR's thoughts are fixed to the original run's count for twins and patches; a twin left free might think longer or shorter.
- Same author.
