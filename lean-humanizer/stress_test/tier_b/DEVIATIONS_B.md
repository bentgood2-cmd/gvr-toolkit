# Deviations from PREREG_B.md (recorded before the Mathlib run)
- Run location: Claude workspace (2 CPU, no GPU) instead of Colab, after the user allowlisted cache.mathlib.org.
- C2-LLM (qwen2.5-coder:7b) and the human audit (P-B6, P-B7) are NOT run here: no GPU, and Ollama's model
  hosts are not allowlisted. They remain available via lean_humanizer_tierB_mathlib.ipynb.
- Everything else (corpus, seed, sampling, C1, C3 operators M1–M8, predictions P-B1–P-B5, P-B8) as registered.
