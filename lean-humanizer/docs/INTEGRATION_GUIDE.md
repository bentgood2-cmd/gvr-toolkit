# Integration guide

## Lake and Mathlib

1. Build the project once so `.olean` files exist:
   ```bash
   cd ~/mathlib4 && lake exe cache get && lake build
   ```
2. Write the proof as a standalone file with the imports it needs (`import Mathlib.Data.Nat.Basic`, …). Lean runs it from inside the project, so imports resolve there.
3. Run:
   ```bash
   lean-humanizer Proof.lean --check-lean --lake-dir ~/mathlib4
   ```

Notes:
- The toolchain on PATH must be the project's (`lean-toolchain`). The extractor is compiled per Lean version.
- A targeted import elaborates far faster than `import Mathlib`. The stress tests import each theorem's own module: the median C1 run was 2.1 s on Mathlib without the second kernel.
- The second kernel uses the project's `LEAN_PATH` (`lake env printenv LEAN_PATH`). Large dependency closures can take a minute or more; see [ORACLE.md § Cost](ORACLE.md#cost).
- Snapshots record `project_rev` (the project's `git rev-parse HEAD`), so drift checks can show a Mathlib bump.

## Local LLM narrators

The LLM only writes prose. Every segment it produces goes through the same verifier, and a model that keeps failing hands repair to the deterministic narrator after `fallback_after` attempts (default 2).

**Ollama**
```bash
ollama pull qwen2.5-coder:7b
lean-humanizer Proof.lean --check-lean --llm-endpoint http://127.0.0.1:11434/api/chat --llm-model qwen2.5-coder:7b
```

**llama.cpp server (OpenAI-compatible)**
```bash
llama-server -m qwen2.5-coder-7b-instruct-q4_k_m.gguf --port 8080
lean-humanizer Proof.lean --check-lean --llm-endpoint http://127.0.0.1:8080/v1/chat/completions --llm-style openai
```

The request asks for JSON matching `JSON_SEGMENT_SCHEMA` (Ollama `format`; OpenAI `response_format: json_schema`) at temperature 0.1. The prompt contains, for every step:
- the raw tactic, the binders it introduces and the names it references;
- Lean's goals before and after it;
- rules that mirror the verifier's checks.

On repair, the prompt adds the previous segments and each finding's code, step and hint.

**Is the narrator's own text certified?** Check the result: if `LocalLLMHumanizerBackend.used_fallback` is true, the deterministic narrator wrote some or all segments. On 60 fresh Mathlib theorems (Tier Q), qwen2.5-coder 7B at Q4_K_M did three things:
- it wrote a usable first answer every time;
- it passed the verifier as written 21 times;
- it repaired a flagged answer once in 39 tries; its repair answers drew the same findings again in 76 of 77 cases.

In practice, a 7B model contributes first drafts, and the deterministic narrator does the repairs. Its commonest faults were a prose sentence or `rewrite` in the `tactic` field, unmentioned binders, and named results the step does not use.

**Other servers.** Pass `transport=callable(url, payload, timeout) -> dict` to `LocalLLMHumanizerBackend`. It must return the server's JSON, with the segments in `message.content` (Ollama) or `choices[0].message.content` (OpenAI style).

## Continuous integration

A job that keeps narrations of a project's key theorems honest:

```bash
# once, when a narration is accepted
lean-humanizer Thm.lean --lake-dir . --check-lean --json --snapshot-out ci/Thm.snap.json > ci/Thm.result.json

# on every toolchain or dependency change
lean-humanizer Thm.lean --lake-dir . --narrative-in ci/Thm.result.json --drift-against ci/Thm.snap.json
# exit 0: unchanged and still verified · 1: no longer verifies · 2: Lean's answers changed (review the narration)

# on machines without Lean (reviewers, docs builds)
lean-humanizer Thm.lean --replay ci/Thm.snap.json --narrative-in ci/Thm.result.json
```

Commit the snapshot with the result. Its seal is in the certificate, so a reviewer can tell when either file was edited.

## Running the Tier Q protocol (deployment model + human audit)

`stress_test/tier_q/` holds a frozen, pre-registered protocol with two halves:
- the deployment model (qwen2.5-coder:7b) narrating 60 fresh Mathlib theorems. This half was run on 2026-12-21 on a 2-core CPU, under `AMENDMENT_Q2.md`: Ollama v0.40.25's own llama-server build with Ollama's launch flags and request body, resumable in chunks with `run_chunk.sh`. Results are in `REPORT_TIER_Q.md`;
- two human raters judging faithfulness. This half is open: give each rater only `audit_blind.csv`, then run `kappa_q.py ratings_A.csv ratings_B.csv audit_key.json`.

To rerun the model half on a GPU, open `stress_test/tier_q/lean_humanizer_tierQ_qwen.ipynb` in Google Colab with a GPU runtime. The notebook does three things:
1. It clones this repository (or takes an uploaded zip) and checks every manifest hash before running.
2. It installs Lean 4.36.0 and the Mathlib v4.36.0 cache, plus Ollama.
3. It runs `runner_q.py` and writes the rating sheets.

After rating, `analyze_q.py` and `kappa_q.py` compute the pre-registered measures. Do not change anything listed in the manifests: a changed file invalidates the run.
