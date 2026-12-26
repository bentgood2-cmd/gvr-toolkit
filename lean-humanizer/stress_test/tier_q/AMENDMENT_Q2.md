# Amendment Q2: running Tier Q in the Claude workspace (before any model run on the corpus)

Written 2026-12-21, after the corpus was frozen (Amendment Q1) and before the model has seen any Tier Q theorem.
The model's only outputs so far were:
- the bundled example (`examples/add_comm_and_omega.lean`);
- one Tier H theorem, which is development data, used to test the harness end to end.

This amendment and the files it adds are hashed into `MANIFEST_Q_pre.v3.sha256` before the run.

PREREG_Q.md planned to run in Colab on a GPU, because this workspace could not reach the model registries. Hugging
Face is now reachable, so the run moves here. PREREG_Q.md, the corpus, the toolkit (v0.5.4) and `runner_q.py` are
unchanged and still match their manifests.

## Changes and why

**1. Hardware.**
- 2 CPU cores (with AVX-512), 7 GB RAM, no GPU, instead of a Colab GPU.
- Measured: prompt processing about 25 tokens/s, generation about 2.7 tokens/s.
- One 4–7-step Tier H theorem took 4 minutes with one model call.

This changes the wall time, not the outputs a given request can produce.

**2. Runtime: Ollama v0.40.25's own llama.cpp server, behind an /api/chat front end.**
- Ollama v0.40.25 serves GGUF chat models by running llama.cpp's `llama-server` as a subprocess and forwarding each `/api/chat` request to it (`llm/llama_server.go`).
- Its Go front end could not be built here: the Go module proxy is unreachable.
- So the run uses:
  - **the server.** `llama-server`, built from Ollama v0.40.25's own CMake target `ollama-llama-server-local`. That is llama.cpp at the commit Ollama pins, `22089e2be`, with Ollama's patch.
  - **the launch flags.** The same flags Ollama passes on a CPU machine at its defaults:
    - a 4096-token context (Ollama's default below 23 GiB of VRAM);
    - one slot, batch 512, flash attention `auto`;
    - context shift with `--keep 4`;
    - no thread or GPU-layer flags.
  - **the front end.** `ollama_shim.py`. It turns each `/api/chat` request into the body Ollama builds (`llamaServerChatRequest`, `llamaServerChatResponseFormat`): Ollama's default options, overridden by the request's `temperature: 0.1`, and the JSON schema as `response_format`. It returns Ollama's response envelope, and logs token counts and timings for every request to `shim_requests.jsonl`.
- **The prompt.** llama-server renders the GGUF's chat template. For this system-plus-user request it is the standard ChatML prompt, `<|im_start|>system\n…<|im_end|>\n<|im_start|>user\n…<|im_end|>\n<|im_start|>assistant\n`. Ollama's Go template for Qwen2.5 renders the same prompt.

**3. Weights.**
- Source: Qwen's official GGUF build `Qwen/Qwen2.5-Coder-7B-Instruct-GGUF`, file `qwen2.5-coder-7b-instruct-q4_k_m.gguf`.
- Revision `13fb94bfda8c8cf22497dc57b78f391a9acb426a`; SHA-256 `509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c`, which matches Hugging Face's LFS hash. `run_chunk.sh` re-checks it before every chunk.
- The Ollama library's `qwen2.5-coder:7b` is the same model, Qwen2.5-Coder-7B-Instruct, at the same quantization, Q4_K_M. Its file packaging may differ.

**4. Request timeout.**
- `LH_LLM_TIMEOUT` is raised from the runner's default of 300 s to 3600 s.
- On this CPU, one call can take several minutes, and the backend treats a timeout like an unusable answer by falling back to the rule-based narrator. At 300 s, the run would measure the hardware, not the model.
- PREREG_Q.md did not fix the timeout.

**5. Resume.** This workspace stops any process after 2 hours. `runner_q2.py` is `runner_q.py` with three changes:
- theorems already in the output file are skipped;
- each theorem's audit items are stored in its row;
- `LH_STOP_AFTER` (here 2400 s) ends an invocation before it starts a new theorem.

`run_chunk.sh` runs one chunk:
1. check every manifest, the toolkit and the model hash;
2. start the server and the front end;
3. run `runner_q2.py`;
4. stop both servers.

The shuffled audit file is written once, from all rows in corpus order.

*Test.* A mock model and an unreachable endpoint were run on three Tier H theorems. One uninterrupted `runner_q.py` run was compared with three `runner_q2.py` invocations of one theorem each. The audit CSV and its key were byte-identical, and so was every row except its wall time.

*Rule fixed now:* if the 2-hour limit ever kills a chunk part-way through a theorem, that theorem is not in the output file. It is rerun from the start in the next chunk, and the report lists it.

## Unchanged
- The narrator request: `/api/chat`, the JSON schema, temperature 0.1, no seed (Ollama's default, `-1`).
- The loop: up to 5 repairs, with fallback after 2 failed model repairs. The second kernel stays off.
- The corpus, the seed, all five predictions and their thresholds, and `analyze_q.py` and `kappa_q.py`.
- **The human audit.** `audit_blind.csv` goes to two human raters. No model, Claude included, fills in or predicts human ratings, so P-Q3, P-Q4 and P-Q5 stay open until the raters finish. This run decides P-Q1 and P-Q2.
