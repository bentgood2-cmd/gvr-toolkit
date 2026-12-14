# lean-humanizer 0.5.4 documentation

lean-humanizer turns a Lean 4 tactic proof into a step-by-step explanation in English and checks that explanation against Lean. It runs a Generate–Verify–Repair (GVR) loop: a narrator (deterministic, or a local LLM) writes one segment per tactic step, a verifier checks every segment against the proof and against Lean's own goal states, and failed segments go back to the narrator with the findings.

A run ends with a certificate. The certificate is a SHA-256 over the theorem, the narrative, what was checked and what Lean (and optionally a second, independent kernel) said.

| Document | Read it for |
|---|---|
| [USER_GUIDE.md](USER_GUIDE.md) | Installing, running the CLI, reading the output, exit codes, what a certificate does and does not mean |
| [VERIFICATION_CODES.md](VERIFICATION_CODES.md) | Every finding code: what triggers it, how it is decided, severity, known limits |
| [ORACLE.md](ORACLE.md) | The second kernel, oracle snapshots, offline replay and drift checks |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the parser, extractor, probes, verifier and loop fit together |
| [API_REFERENCE.md](API_REFERENCE.md) | The Python API: classes, parameters, data models |
| [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) | Lake/Mathlib projects, local LLM servers, CI use |
| [EVALUATION.md](EVALUATION.md) | How the toolkit was evaluated and how to reproduce every tier |

The research paper is in `papers/lean-humanizer/` at the repository root.

## The short version

```bash
pip install ./lean-humanizer            # no Python dependencies
lean-humanizer proof.lean --check-lean  # Lean 4 must be on PATH
```

With `--check-lean` the verifier asks Lean for the goal state before and after every step, checks formulas in the prose in place, audits the axioms, and (if `leanexport` and `nanoda_bin` are installed) re-checks the proof with a second kernel. Without it, only the structural and grounding checks run, and the output says the proof was not kernel-checked.

## What it does not do

The verifier checks what the prose *claims*, as far as Lean can decide it. It does not check that the explanation is good, complete or insightful, and an error stated only in words ("this works because the function is monotone") is not caught. In the held-out tests, 0 of 9 such errors were caught. See [USER_GUIDE.md § What a certificate means](USER_GUIDE.md#7-what-a-certificate-means).

## Licence

Proprietary. Copyright (c) 2026 Brett Goodwin. All rights reserved. Excerpts of Mathlib and Lean core in the test corpora are Apache-2.0; see `third_party_licenses/`.
