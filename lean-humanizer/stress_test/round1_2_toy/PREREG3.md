# Pre-registration — HELD-3 (toolkit v4), written before v4 exists
Corpus: corpus3/V01–V08 (kernel-verified, Lean 4.36.0). Outputs: authored_outputs3.py (Claude as LLM).
Classes: H, N1 (semantic), N2e (English named result), N2l (Lean-style name in plain prose), N3 (code-span fake), N4 (binder), plus S1–S12.
Run exactly once on frozen v4. v4 is developed only against corpora already seen (corpus, corpus2).

Predictions:
- P1 H false reject: 0/8 (ERROR findings). UNVERIFIED_CLAIM warnings on H are allowed but counted.
- P2 N1: detected exactly where the prose states a formula refutable in context: V03, V07, V08 → 3/8.
  V01, V02, V04, V05, V06 undetected (V02 may raise UNVERIFIED_CLAIM warning; warnings are not detections).
- P3 N2e (English named results): 8/8 detected.
- P4 N2l 4/4, N3 4/4, N4 4/4, S1–S9 100%, S10–S12 no crash.
- P5 Kernel: 8/8 sources verified; v4 performs no more Lean process launches than v3 per engine run.
