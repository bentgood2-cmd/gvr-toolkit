# Changelog

## Round MG prepared (26 December 2026)

- `studies/mg/`: rounds M1 and M2 pre-registered on gpt-oss-20b, frozen before anything was run on that model, for the author
  to run after the locked study's confirm run. One command (`run_mg.py all`) builds the engine, finds the model, computes
  the neighbourhoods, runs the practice and held-out questions with no human step between them, and prints the verdicts.
  Tested end to end on a scratch copy with Qwen2.5-3B as a stand-in: it ran through, reproduced M1's neighbourhood file
  byte for byte, re-scored without re-running, refused a second held-out run, and refused to run with a changed file.
  Instructions: `studies/mg/RUN_MG.md`.

## Round M2 (26 December 2026)

- `studies/m2/`: round M1 replicated on Llama-3.1-8B-Instruct, with the tested edit fixed in advance (E1, all layers) and a
  last-third-only edit (E4) added. Six of seven predictions supported: the testbed's edit failed the positive control
  (20/55, narrowly) and E1 passed it (40/55); under E1 the answer depended on the unnamed bridge (24/30), also outside the
  languages group (10/11); E4 alone did nearly as well (23/30). Undecided: the comparison with copying the answer word
  (19/29). On this model a bridge's readout direction can overlap its answer's (Portugal and Portuguese), so that control
  cannot separate use from a direct effect there. See `studies/m2/REPORT_M2.md` and the paper's §7.5.
- No locked file and no file of round M1 changed.

## Round M1 (26 December 2026)

- `studies/m1/`: a pre-registered round on Qwen2.5-3B-Instruct asking whether a stronger erasure passes the positive control
  that the testbed's erasure failed. Four edits were made through the engine's existing erase command; the practice questions
  selected E1 (the testbed's words, all layers), and 58 new held-out questions were run once. All six predictions were
  supported: the testbed's edit failed the positive control (5/53), E1 passed it (39/53), and under E1 erasing the unnamed
  bridge hurt the answer more than every decoy (25/26) and more than copying the answer word (24/26). Most scored two-hop
  questions (19/26) are one relation type. See `studies/m1/REPORT_M1.md` and the paper's §7.4.
- No locked file changed; the gpt-oss study's held-back questions and bridges were not used.

## Paper (26 December 2026)

- `papers/mindtwin/`: *mindtwin: A Live Layer-by-Layer Monitor with a Dormant Twin for Controlled Interventions, and a
  Pre-Registered Test of Hidden Middle Steps*, with the scripts and data behind every number (simulated operating
  characteristics of the frozen analysis; the practice set on Qwen2.5-3B-Instruct, stopped by the pre-registered accuracy
  gate and then run as exploration). No file in `mindtwin/` changed; the gpt-oss confirm run is still to come.

## 0.1.0 (26 December 2026)

First release in this repository.

- The live monitor (`mindtwin`, `engine.cpp`, `page.html`) and the pre-registered testbed (`testbed`, `PREREG.md` with
  Amendments 1 and 2, `questions.json`) are added exactly as delivered on 24 December 2026. The four locked files match
  `MANIFEST.sha256`, whose own hash is `0f4cd30d17792407`.
- One change: the launcher's default working folder. It was always `/mnt/comfystorage/mindtwin`, the author's data
  drive, so on other machines root created that path and anyone else was told to `sudo mkdir` it. It is now `--home`,
  else `$MINDTWIN_HOME`, else `/mnt/comfystorage/mindtwin` where that drive exists, else `~/.local/share/mindtwin`.
  Behaviour on the author's laptop is unchanged. The launcher is not a locked file, and the testbed's run header records
  the manifest and the llama.cpp commit, not the launcher, so the pre-registration is unaffected.
- New test `tests/test_home.py`. It fails on the old launcher (3 of 4 checks that apply) and passes on the new one.
- Verified for this release: engine built from scratch at llama.cpp `3eb48dc7`, then engine 24/24, probe 30/30,
  measuring step, testbed 27/27 and working folder 8/8 on a tiny random-weight gpt-oss model; the page server
  refuses foreign hosts, foreign origins and non-JSON posts.
