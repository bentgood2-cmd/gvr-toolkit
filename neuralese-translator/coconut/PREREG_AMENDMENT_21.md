# Amendment 21 — transfer to a third released model built by a different method: Coconut (GPT-2)

Written 2026-12-22 UTC after Amendment 20's confirmatory run (Y1–Y6 final), BEFORE any translator output on the held-out set below.

## Model
`ModalityDance/latent-tts-coconut` (MIT; sha256 ad7f3ce8…be390): Coconut [Hao et al.] on GPT-2 for GSM8k, released with LatentTTS
(arXiv:2510.07745). Coconut learns its continuous thoughts by a curriculum that replaces chain-of-thought steps with latent
positions; CODI learns them by self-distillation. Coconut feeds the last-layer hidden state back unchanged (no projection).

## Harness (no module is replaced)
`latent_runner.py`: an explicit adapter object (`Runner`) with prefix / tail / lens_num copied from `audit.py`, and `translate()`,
audit11's loop copied with an optional correctness gate. Checks:
- `test_latent_runner.py`: `translate()` with a CODI-GPT2 adapter reproduces 6 of A14's frozen rows exactly.
- `test_coconut_reference.py`: the cached Coconut adapter matches an independent no-cache implementation of Coconut's rule
  (facebookresearch/coconut `coconut.py`) to within 2e-5 on every latent, with identical answers. Meta's `coconut.py` itself expects
  tuple-style KV caches and does not run with this transformers version.
- Fidelity: greedy GSM8k accuracy on dev problems 0–299 is 102/300 = 34.0% (paper: 34.1%), decoding up to 64 tokens; a 24-token
  cap changed 14/300 answers, so the Coconut adapter decodes up to 64.
- A pipeline check on 20 dev problems (200–219) ran without errors; its numbers were not used to set predictions.
Route validity: frozen A12 judge (`route.py`). Monitor statistics: `monitor_stats_v2.py` (A20's fix of the zero-odds-ratio defect).

## Data
400 GSM8k test problems from 300–1318, `random.Random(20270104)` (`splits_a21.json`); Coconut has never been run on them. Every
problem is translated (no correctness gate); translator measures are on correctly answered problems, as in A13.

## Predictions (held-out; values from the CODI rounds A10–A15)
- **Z1** ≥ 95% of Tier R gloss units identified (one functional class).
- **Z2** Testable constant decoys fail Tier R in ≥ 97% of cases.
- **Z3** Concept precision of scorable Tier C glosses ≥ 80%.
- **Z4** Tier C glosses on ≥ 25% of correctly answered problems.
- **Z5** Reference misses route-valid more often than the control: one-sided binomial p < 0.01 with ≥ 5 misses.
- **Z6** Monitor v2 (verified units − refuted values, gold-free) AUROC for correctness ≥ 0.60 over all 400 problems.
- **Z7** MH odds ratio (by reference steps) of a correct answer for "refuted value present" has 95% CI upper bound < 1.

## Threats (declared)
- The translator was designed on CODI; Coconut's thoughts may be organised differently (it was trained to replace whole steps).
- GPT-2 BPE lens tokens; numbers above three digits are unreadable, as before.
- The 400 problems were held-out sets for the CODI rounds; they are fresh for Coconut.
- Same author.
