# Amendment 7: a released latent reasoning model (CODI-Llama-3.2-1B)

This folder holds the eighth round: the first test on a latent reasoning model that was not trained here.

## Model

[`zen-E/CODI-llama3.2-1b-Instruct`](https://huggingface.co/zen-E/CODI-llama3.2-1b-Instruct) (MIT), trained with CODI on GSM8k-Aug.
The checkpoint contains the full Llama-3.2-1B-Instruct weights, CODI's LoRA adapters (r = 128, α = 32) and its projection layer.
`merge.py` folds the LoRA into the base weights (scale α/r = 0.25) and saves bf16 weights; the gated Meta repository is not
needed. The tokenizer and config come from the ungated mirror `unsloth/Llama-3.2-1B-Instruct`.

`codi_model.py` reproduces `zhenyi4/codi` `test.py` inference exactly: question tokens + `<bot>`; six latent iterations, each
feeding `prj(h_last)` back as the next input; then `<eot>` and greedy decoding; answer = last number in the output.
Thoughts h0–h5 are read with the logit lens before the projection, as in CODI's `probe_latent_token.py`.

## Why this round is an audit, not a translation test

Natural word problems have no exact semantics for "what if this step's result were v′". The only readout available is the
problem's reference solution program (GSM8k's `<<expr=value>>` steps). Using it means which step a thought holds is proposed
from the reference values, so this round tests **causal faithfulness**: when a thought appears to hold a step's value, does the
model use it the way the program says? See `PREREG_AMENDMENT_7.md`.

## Tests

| Test | What is substituted | Passes if |
|---|---|---|
| V_sub | the fed latent(s) by a donor latent from another dev problem whose thought reads the same value | the answer is unchanged |
| V_int | the same latent(s) by donors reading 3 other values whose program-implied answers differ | ≥ 2 of 3 answers equal the implied answer |
| Fault | a gloss with a wrong value | rejected |
| Ablations | all six latents zeroed; each latent zeroed; all six transplanted from another problem | (measured) |

"Single" substitutes the one thought the gloss is about; "carriers" substitutes every thought of the problem whose lens reads
the same value.

## Reproduce

```bash
# 1. weights (3.4 GB) and tokenizer/config
curl -L -o codi_ckpt/pytorch_model.bin https://huggingface.co/zen-E/CODI-llama3.2-1b-Instruct/resolve/main/pytorch_model.bin
sha256sum -c MANIFEST_A7_pre.sha256          # includes the checkpoint hash
python3 merge.py                              # writes merged_bf16.safetensors, prj.pt, config.json
# 2. donor bank from dev (~11 min on 2 CPU cores) and the held-out audit (~3.5 h)
python3 audit.py bank
python3 run_heldout_resumable.py
python3 analyze_a7.py heldout
```

Paths in the scripts point to `/home/claude/codi_real`, `/home/claude/codi_ckpt` and `/home/claude/llama_base`; edit `HERE`
in `codi_model.py` and `audit.py` to run elsewhere. The merged weights are not included in the repository (3 GB); their
SHA-256 is in `MANIFEST_A7.sha256`, and `merge.py` regenerates them from the hashed checkpoint.

## Results

<!-- A7RESULTS -->
