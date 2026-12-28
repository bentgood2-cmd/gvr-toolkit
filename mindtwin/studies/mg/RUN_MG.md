# The gpt-oss runs, in order

Two runs on the laptop, from one copy of the repo: the locked study (`testbed dev`, then `testbed confirm`), then round MG.
Neither ever puts a held-back question to the model except `testbed confirm` itself, once.

## 0. Before starting

Merge PRs #14 and #15 (either order), then get the repo and the packages the neighbourhood step needs:

```
cd /mnt/comfystorage/mindtwin && (git -C gvr-toolkit pull || git clone https://github.com/bentgood2-cmd/gvr-toolkit.git)
```
```
sudo apt install python3-pip python3-numpy
```
```
pip install --user --break-system-packages /mnt/comfystorage/mindtwin/llama.cpp/gguf-py
```

Free the memory Ollama holds, keep the laptop plugged in, and stop it sleeping:

```
ollama stop gpt-oss:20b
```

## 1. The locked study: practice run

```
cd /mnt/comfystorage/mindtwin/gvr-toolkit/mindtwin && ./testbed dev
```

It reuses the engine already built in `/mnt/comfystorage/mindtwin` and the same copy of gpt-oss. First it tries three ways of
putting the questions and keeps the one the model answers best. Then:

- **"only N% right at best, too few to study"**: the pre-registered gate (60 %) stopped it and nothing was saved. Skip step 2,
  send the printed output, and go to step 3.
- **It finishes**: go to step 2. If the instrument checks failed, step 2 refuses to start; that is the pre-registered rule,
  so go to step 3.

## 2. The locked study: the real run (counts once)

```
./testbed confirm
```
```
./testbed report
```

Send back `dev.jsonl`, `confirm.jsonl` and the report pages from `/mnt/comfystorage/mindtwin/results/`.

## 3. Round MG

```
cd /mnt/comfystorage/mindtwin && MINDTWIN_HOME=/mnt/comfystorage/mindtwin python3 gvr-toolkit/mindtwin/studies/mg/run_mg.py all
```

In order, it checks its frozen files, computes the neighbourhoods (under a minute here), runs the 22 practice questions, then
the 58 held-out questions, then prints the verdicts. It has no accuracy gate. Expect several hours. If it stops, run the same
command again: it carries on where it left off, and the held-out run still counts once.

Send back the verdict table it prints, plus these files from `gvr-toolkit/mindtwin/studies/mg/`:
`results_mg_dev.jsonl`, `results_mg_heldout.jsonl`, `neighbours_mg.json`, `results_mg.json`.

If it stops with an error before any question runs, send the error. Nothing will have been measured, so it can be fixed and
started again.

## What has been checked in advance (28 December)

On the official gpt-oss-20b file: the neighbourhood step runs; every edit reaches the rows the runner expects, last layer
included; the model answers in its final channel. Fluorine, swan and kangaroo have no single-token form in gpt-oss's
vocabulary, so their questions are skipped by the existing rule. `papers/mindtwin/check_returned.py` checks the returned
files and re-runs the frozen analyses.
