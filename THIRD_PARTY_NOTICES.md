# Third-party notices

The Work is proprietary (see LICENSE), except for the following third-party material,
which remains under its own licence.

| Material | Where | Licence |
|---|---|---|
| QuixBugs benchmark programs and test cases (Copyright 2017-2019 James Koppel) | `gvr-live/quixbugs/`, and the programs recorded in `site/` | MIT. Full text in `gvr-live/quixbugs/LICENSE` |
| Theorem statements and proofs excerpted from Mathlib (Copyright the Mathlib contributors) | `lean-humanizer/stress_test/*/corpus_real/`, `lean-humanizer/stress_test/*/population.json*`, theorem names and goal states in the result files | Apache License 2.0. Full text in `lean-humanizer/third_party_licenses/Mathlib-LICENSE-Apache-2.0.txt`. Excerpted files are renamed (`lhs_` prefix) and wrapped with the imports needed to compile alone. |
| Theorems excerpted from the Lean 4 core library (Init, Std; Copyright Microsoft Corporation and the Lean FRO) | `lean-humanizer/stress_test/tier_a_core/` | Apache License 2.0. Full text in `lean-humanizer/third_party_licenses/Lean4-LICENSE-Apache-2.0.txt` |
| Patches to the `more-itertools` library | `gvr-toolkit/experiments/set_partitions_distinct.patch`, `gvr-toolkit/experiments/exactly_n.patch` | These modify `more-itertools`, which is MIT-licensed. A patch submitted upstream is contributed under that project's licence. |

Tools that lean-humanizer runs but does not include (Lean 4, Lake, `leanexport`/lean4export, `nanoda_bin`,
Ollama and the qwen2.5-coder model) are used under their own licences.

Python packages installed as dependencies (numpy, scipy, torch, scikit-learn, and optionally anthropic,
fastapi, uvicorn, matplotlib, markdown, pytest) are not redistributed here and are
used under their own licences.

The neuralese-translator's latent reasoners follow the design of Coconut (facebookresearch/coconut, MIT) and its logit-lens generator follows CODI's `probe_latent_token.py` (zhenyi4/codi). Both were read as references; no code or weights from either project are included.

The neuralese-translator's CODI audit (`neuralese-translator/codi/`) includes the GSM8k test set (`gsm8k_test.parquet`,
openai/gsm8k, MIT licence, Copyright (c) 2021 OpenAI) and a donor bank of latent vectors computed from the
zen-E/CODI-llama3.2-1b-Instruct model (MIT). The model weights themselves are not included.

Round A13 (`neuralese-translator/codi_gpt2/`) runs the released zen-E/CODI-gpt2 checkpoint (MIT) with the GPT-2
configuration and tokenizer from openai-community/gpt2 (MIT). Only `config.json` (derived) and a checkpoint hash are included;
the weights are not.

Round A16 (`neuralese-translator/svamp/`) uses SVAMP (Patel, Bhattamishra and Goyal, NAACL 2021; MIT per the dataset card), downloaded from the
Hugging Face dataset ChilleD/SVAMP; the rows it reads are not redistributed, only their hashes.

Round A18 (`neuralese-translator/svamp_units_pos/`) uses spaCy (MIT) and its en_core_web_sm model, installed separately and
not included; only their versions and a hash of the model files are recorded.

Round A19 (`neuralese-translator/svamp_units_lex/`) reads Open English WordNet 2023 (CC BY 4.0; McCrae et al., GWC 2019) from
the Hugging Face copy jon-tow/open-english-wordnet-synset-2023. The data are not included; `lexicon.py` records its hash.

Rounds A20 (`neuralese-translator/gsmplus/`) and A25 (`neuralese-translator/gsmplus_selective/`) read GSM-Plus (Li et al., ACL 2024; new contributions CC BY-SA 4.0) from the
Hugging Face dataset qintongli/GSM-Plus. Its text is not included; only item indices, results and a hash of the file are.

Round A21 (`neuralese-translator/coconut/`) runs the released ModalityDance/latent-tts-coconut checkpoint (Coconut on GPT-2,
MIT; LatentTTS, arXiv:2510.07745). The weights are not included; a hash is. Its reference code is facebookresearch/coconut (MIT).

Round A26 (`neuralese-translator/sigreg/`) implements SIGReg from its definition in LeJEPA (Balestriero & LeCun,
arXiv:2511.08544). The reference implementation (rbalestr-lab/lejepa) is licensed CC BY-NC 4.0; it was read, and none of its code
is included.

Round A28 (`neuralese-translator/colar/`) runs the released ModalityDance/latent-tts-colar checkpoint (CoLaR; MIT per its model
card; base model meta-llama/Llama-3.2-1B-Instruct, which Meta distributes under the Llama 3.2 Community License). The weights are not
included; a hash is. The adapter follows LatentTTS (github.com/ModalityDance/LatentTTS, MIT); no code is copied from it except the
two-layer latent-head definition and the answer-extraction rule, each a few lines, marked in `colar/colar_runner.py`.

mindtwin (`mindtwin/`) builds against llama.cpp (ggml-org/llama.cpp, MIT, Copyright the ggml authors), which its launcher
fetches at a pinned commit on first use; `engine.cpp` uses llama.cpp's C API and its bundled nlohmann/json (MIT), with
llama.cpp's example programs read as references for that API. None of llama.cpp is included here. The model it runs,
gpt-oss-20b (OpenAI, Apache License 2.0), is read from Ollama's copy or downloaded from ggml-org/gpt-oss-20b-GGUF on first
use; no weights are included. Its tests read the tokenizer file `models/ggml-vocab-gpt-2.gguf` and use the gguf Python
package, both from that llama.cpp checkout.

The mindtwin paper's exploratory run (`papers/mindtwin/`) used Qwen2.5-3B-Instruct (Qwen Team; Qwen Research License, per its
model card), downloaded as `qwen2.5-3b-instruct-q4_k_m.gguf` from Qwen/Qwen2.5-3B-Instruct-GGUF at a pinned revision. No weights are
included; `papers/mindtwin/data/qwen2.5-3b-dev.jsonl` holds the testbed's measurements and the model's short answers.

argot (`argot/`) runs the released zen-E/CODI-gpt2 and ModalityDance/latent-tts-coconut checkpoints (both MIT). Neither
checkpoint is included. The compact weight edits in `argot/patch/`, `argot/loop/` and `argot/skill/` were computed from them. It trains and
checks on GSM8K (openai/gsm8k, MIT); the data files are not included in `argot/`. Its search for primitives follows the objective used by
Stitch (mlb2251/stitch) and DreamCoder; no code from either is used. Rounds 11 to 14 (`argot/othello/`, `argot/blur/`, `argot/alone/`, `argot/bugs/`) run the Othello-GPT checkpoints of
Li et al. (likenneth/othello_world, MIT), downloaded from NeelNanda/Othello-GPT-Transformer-Lens; the weights are not included, and the
model and the game are reimplemented there. Rounds 15 to 18 (`argot/language/`, `argot/reader/`, `argot/gvr/`, `argot/ask/`) run Qwen2.5-1.5B (Qwen Team, Apache License 2.0) and
SmolLM2-1.7B (Hugging Face, Apache License 2.0); neither set of weights is included. The game files in these folders were generated by the championship checkpoint's own play.
