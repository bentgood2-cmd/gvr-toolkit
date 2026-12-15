# User guide

## Requirements

- Python 3.11 or later (developed on 3.13).
- `torch` (CPU is enough; developed on 2.15), `numpy`, `scikit-learn`.
- Two CPU cores and 4 GB of memory. No GPU is needed: every model has about 0.8 M parameters.

```bash
pip install torch numpy scikit-learn
cd neuralese-translator
```

All commands run from the `neuralese-translator/` folder; the scripts find their modules through `harness/`.

## Check the frozen materials

Each round froze its pre-registration, data, code, models and dev state by SHA-256 before its held-out run.

```bash
python3 harness/verify_manifests.py        # reports, per manifest, which files still match
sha256sum -c MANIFEST_A6.sha256            # the final freeze: every file must match
```

`MANIFEST.sha256` (round 0) reports two changed files, `harness/score.py` and `harness/translator.py`: Amendment 1
edited them after round 0's confirmatory run (the causal-only option and the verifier fix). Every later manifest matches in full.

## Reproduce a held-out result

Each held-out run loads the frozen dev state and never refits. Typical times on two cores:

| Round | Command | Time |
|---|---|---|
| A0 | `python3 harness/score.py heldout` | ~2 min |
| A1 | `USE=causal TAG=_m2c python3 harness/score.py heldout2 results/model_obf.pt` | ~2 min |
| A2 | `python3 harness/score2.py heldout3 results/model_tree.pt tree discover m3` | ~2 min |
| A3 | `python3 harness/score3.py heldout4 results/model_table.pt table m4` | ~2 min |
| A4 | `python3 harness/score4.py heldout5 results/model_table2.pt table2 m5` | ~2 min |
| A5 | `python3 harness/score5.py heldout6 results/model_table2.pt table2 m5` | ~3 min |
| A6 | `python3 harness/score6.py heldout7 results/model_table3.pt table3 m6` | ~3 min |

Each writes `results/<round>_<split>_<tag>.json` and prints a summary. Results are deterministic for a fixed PyTorch
build; across builds, floating-point differences can change a handful of borderline verdicts.

## Reproduce the CODI audit (A7)

See [`../codi/README.md`](../codi/README.md): download the 3.4 GB checkpoint, check its hash, run `merge.py`, then
`audit.py bank`, `run_heldout_resumable.py` (~3.5 h on two cores) and `analyze_a7.py heldout`.

## Rerun discovery on dev

Running a scorer on `dev` refits everything (vocabulary, prototypes, named clusters, probes) and overwrites the dev state:

```bash
python3 harness/score6.py dev results/model_table3.pt table3 m6     # ~5 min
```

The new state then differs from the frozen one only if the code or the PyTorch build differs.

## Retrain a model

```bash
python3 harness/train.py 2500,1500,1500,2500               # M1  (~45 min on two cores)
python3 harness/train_obf.py 3000 0.3 1000                 # M2 from M1
python3 harness/train_tree.py 2000,1200,1200,2500          # M3
python3 harness/train_table.py 2500,1200,1200,2500         # M4
python3 harness/train_table2.py 3000,1500,1500,3000        # M5
python3 harness/train_table3.py 3500,1500,1500,3000        # M6
```

Arguments are steps per curriculum stage. Retrained weights will differ from the published checkpoints; the published
results refer to the checkpoints hashed in the manifests.

## Translate your own latent model

The translator needs four things from a model, all available through `harness/translator.py`:

1. a way to run the model and read its latents (`encode`);
2. a way to replace latent k and recompute everything after it (`run_latent(..., override=...)`);
3. the model's own answers;
4. a readout `consequence(problem, k, v)`, either written by hand or produced by discovery (`discover`, `grow`, `grow2`, `grow3`).

To use a different model, wrap it so `model.tok`, `model.hidden` and `model.logits` behave as in `harness/model.py`,
or reimplement `encode` and `answers_with` for your model. The verifier, generators and repair stages need nothing else.

## Reading the results files

Every scorer writes a JSON file. The fields used most:

| Field | Meaning |
|---|---|
| `model_accuracy` | Correct answers / problems, with `ci95`. |
| `translation_correct_items` (or `verifier_new` / `verifier_old` from A5) | Per step and pooled: `coverage`, `precision`, and from A0–A4 `lens_top1_acc`. |
| `verifier_faults` / `faults` | Per fault class: rejections / planted glosses. For `clean` this is the false-reject rate; otherwise detection. |
| `vocabulary` | For each step, the accepted hypothesis E, readout F, and intervention score. |
| `accepted_by_stage` | Which generator or repair stage produced each accepted gloss, and how many abstained. |
| `examples` | A few translated problems with their glosses and the true values. |

Every count is a `{k, n, p, ci95}` record; `ci95` is the Wilson 95 % interval.
