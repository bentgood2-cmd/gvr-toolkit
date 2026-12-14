# Architecture & Formal Invariants

## 1. Closed-Loop GVR Pipeline
1. **Lean 4 Kernel Hook (`Lean4SubprocessChecker`)**: Optionally verifies the raw `.lean` source via `lake env lean` or `lean` and rejects `sorry`/`admit` placeholders (`LEAN_KERNEL_REJECTED`).
2. **Structural Tactic Parser (`Lean4ProofParser`)**: Extracts theorem signatures, `calc` blocks, `| pattern =>` induction/cases branches (binding branch variables into `introduced_symbols`), `simp only [...]` lemma lists, and terminal tactics.
3. **Generate (`LocalLLMHumanizerBackend` / `RuleBasedHumanizerBackend`)**: Enforces a strict JSON Schema (`segments: [{step_id, tactic, prose, cited_symbols}]`) over local Ollama or OpenAI-compatible `llama.cpp` endpoints, falling back cleanly if offline.
4. **Verify (`ProofAlignmentVerifier`)**: Enforces 100% step coverage, monotonic dependency order, scoped symbol grounding, binder naming, tactic parity, zero rhetorical leaps, and terminal closure.
5. **Repair & SHA-256 Attestation**: Feeds structured `VerificationFinding` hints back into the repair loop until convergence, emitting a deterministic SHA-256 certificate.
