# API & CLI Reference

## New Components
* `LocalLLMHumanizerBackend(endpoint, model, api_style="ollama", timeout_sec=20.0, transport=None)` in `lean_humanizer.llm_backend`
* `Lean4SubprocessChecker(lean_bin="lean", lake_bin="lake", project_dir=None, timeout_sec=30.0, strict_binary=False)` in `lean_humanizer.repl`
* `ProofAlignmentVerifier(compiler=None)` in `lean_humanizer.verifier`

## CLI Options
```text
lean-humanizer <file.lean>
  --max-repairs N          Max GVR repair iterations (default: 5)
  --json                   Emit full JSON trace & certificate
  --check-lean             Run live Lean 4 / Lake subprocess check
  --strict-lean            Fail if Lean 4 binary is missing from PATH
  --lake-dir DIR           Path to Lake project directory
  --llm-endpoint URL       Local Ollama or llama.cpp chat endpoint URL
  --llm-model MODEL        Model tag (default: qwen2.5-coder:7b)
  --llm-style {ollama,openai}
```
