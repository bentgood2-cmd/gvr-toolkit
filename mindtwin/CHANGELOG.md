# Changelog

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
