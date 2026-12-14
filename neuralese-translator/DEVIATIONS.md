# Deviations from pre-registration

## D1 (Amendment 1, M2 training objective) — 2026-12-14 UTC, before any heldout2 run
Pre-registered: obfuscation penalty = entropy of the logit lens (KL to uniform).
Training-monitor evidence (step 250): KL fell 3.07 -> 0.07 but lens top-1 stayed 100/99.9/99.7% — the model flattened the
distribution while keeping the true value as argmax by a tiny margin. The pre-registered penalty therefore cannot satisfy the
A2 manipulation check by construction.
Change: add a rank term, relu(logp_lens[true value] - mean_v logp_lens[v]), which pushes the true value's lens score down to
the average (not below, so the lens does not become an inverted readout). Predictions A1–A6 unchanged.

## D2 (Amendment 1, M2 training hyperparameters) — before any heldout2 run
With LAM=1.0 from step 0 the model collapsed: answer accuracy 5.5-7.7% at steps 250-1000 (chance 4.3%), lens at chance.
Change: LAM=0.3, linearly ramped from 0 over the first 1,000 of 3,000 steps. Objective otherwise as D1. Predictions unchanged.
