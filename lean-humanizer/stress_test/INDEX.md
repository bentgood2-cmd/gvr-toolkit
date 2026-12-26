# Stress-test index (all rounds)

Every tier was pre-registered and hashed before running; the HELD sets were run exactly once on a frozen toolkit.

| Tier | Corpus | Toolkit | HELD n | False reject | Convergence | M2–M8 | M1 error (error+warning) | Predictions |
|---|---|---|---|---|---|---|---|---|
| Rounds 1–2 | 26 hand-made core theorems, Claude as LLM | 0.4.2–0.4.4 | 6–8 | 0/12–0/16 | 100% | 100% | — | mixed; see `round1_2_toy/` |
| A | Lean core (Init/Std) | 0.4.5 | 477 | 1.9% | 98.1% | 99.7–100% | 19.4% (89.4%) | 6 ✔, 2 ✘ |
| B | Mathlib | 0.4.7 | 224 | 0.4% | 99.6% | 100% | 14.6% (78.0%) | 6 ✔, 1 ✘, 2 not run |
| C | Mathlib (fresh files) | 0.4.8 | 235 | 0.0% | 100% | 100% | 75.9% (77.0%) | 6 ✔, 1 ✘ (soundness bug found) |
| D | Mathlib (fresh files) | 0.4.9 | 227 | 0.0% | 100% | 100% | 93.8% (95.8%) | 7 ✔ |
| E | Mathlib (fresh files) + semantic faults M9–M11 + 12 Claude narrations | 0.5.0 | 235 | 0.0% | 100% | 100%; M9 97.1%, M10 100%, M11 100% | 95.1% (97.6%) | 7 ✔, 1 ✘ (2/12 honest narrations rejected) |
| F | Mathlib (fresh files), oracles: second kernel + snapshot replay | 0.5.1 | 162 | 0.0% | 100% | offline replay: 0 unsound passes / 1,122 | 89.5% live, 96.5% offline | 5 ✔, 1 ✘ (the tamper operator produced one valid proof) |
| G | Mathlib (fresh files) + 12 fresh Claude narrations | 0.5.2 | 162 | 0.0% | 100% | 100%; M9 97.4%, M10 100%, M11 100% | 96.7% | 6 ✔ |
| H | Mathlib (fresh files) + 12 fresh Claude narrations | 0.5.3 | 163 | 0.0% | 100% | 100%; M9 100%, M10 100%, M11 100% | 97.0% | 5 ✔, 1 ✘ (1/12 honest narrations rejected; bug disclosed before the run) |
| Q | 60 fresh Mathlib theorems; qwen2.5-coder 7B (Q4_K_M, CPU) as narrator; two human raters | 0.5.4 | 60 | — | 100% (60/60; 38 via fallback) | — | — | 1 ✔, 1 ✘ (model's own text certified 22/60; its repairs fixed 1/39), 3 open until the human ratings are in; see `tier_q/REPORT_TIER_Q.md` |

Defects found and fixed by the loop:
- 0.4.5: Lean-printed names rejected; probe abort read as success (soundness); misread functional operators; `match h :`.
- 0.4.6: open namespaces shortening axiom names; `?` inside identifiers; cited prefixes; plural "lemmas"; match alternatives; `rename_i`; lambda binders.
- 0.4.7: auto-param `:= by` in signatures.
- 0.4.8: regex scope tracking in the axiom audit; `<;>` continuations; `⋯`-elided goals; vacuity masking misquotes; 100× outlier slowdown.
- 0.4.9: linter-echoed traces read as executed probes on Mathlib (soundness).
- 0.5.0: constructor tags taken for binders; `suffices … by` tails unread; "contradiction" on a `False` goal; `x :: l` read as a hypothesis; co-located probes silenced; shadowed names; `next` labels quoted as code.
- 0.5.1: a sealed snapshot shared state with its recorder (seal broke).
- 0.5.2: single probe retry let a skipped probe read as a failure (false reject, introduced in 0.5.0); binder commas cut hypothesis types; English after unquoted formulas; dot-notation lemma names.
- 0.5.3: tactic quotes outside the old list; formulas with `⟨…⟩` skipped; let-bound types; `?_` alternatives; snapshot version.
- 0.5.4: arm binders judged in another branch (false reject, Tier H); terms continued on a later line split into steps.

Deployment model (Tier Q, run 2026-12-21 in the workspace under `tier_q/AMENDMENT_Q2.md`): every first answer was valid JSON with the right steps. The verifier accepted 21/60 as written. The model ignored repair findings in 76 of 77 repair answers, so 38 theorems were certified only after the deterministic narrator took over. The workspace shut down twice mid-run, and the two theorems in progress were rerun from the start under the rule fixed in advance (`tier_q/INTERRUPTIONS.md`).

Semantic checks (0.5.0+): stale "goal becomes", false "closes the goal", wrong `h : T`, wrong rewrite direction. Errors stated only in words are not caught (Tiers G–H: 0/9).

Oracle (0.5.1+): independent kernel (nanoda) agreed with Lean on 487/487 theorems (Tiers F–H); offline replay of snapshots reproduced every live verdict and never passed a narration live Lean rejected.

Still not measured: the deployment LLM (qwen2.5-coder:7b) and the human faithfulness audit. Tier Q is pre-registered with its corpus frozen; run `tier_q/lean_humanizer_tierQ_qwen.ipynb` in Colab on a GPU.

`tier_a_core/population.json` is stored gzipped (`gunzip -k` it before re-running `tier_a_core/sample.py`).
