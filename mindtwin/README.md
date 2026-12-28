# mindtwin

**Watch a local language model choose each word, layer by layer, and experiment on a dormant copy of it while it talks.**

A pre-registered testbed asks one question that can be settled: when a model needs a hidden middle step to answer
(Eiffel Tower → *France* → Paris), is that step really there, and does the answer depend on it?

## Status (0.1.0)

- **Engine, page and testbed pass all their checks** on a tiny random-weight gpt-oss model, which has no knowledge but
  uses every tensor and code path of the real one. For this release the engine was built from scratch at the pinned
  llama.cpp commit: engine 24/24, probe 30/30, measuring step passed, testbed 27/27, working folder 8/8.
- **It has run on gpt-oss-20b** on the author's laptop (CPU only, Ollama's copy of the model), and the readings looked
  sensible. Nothing about that model has been measured yet.
- **The testbed's predictions are locked** (`PREREG.md`; manifest hash `0f4cd30d17792407`). There have been two
  amendments, both made before any bridge, erasure or mirror number on a trained model was looked at. The confirm run had
  not started when this snapshot was taken (24 December 2026). Publishing it here gives the locked plan a public
  timestamp before that run.

- **Round M1** (`studies/m1/`, pre-registered, on Qwen2.5-3B-Instruct): the testbed's erasure failed its positive control
  on fresh questions (5/53), while the same words erased across all layers passed it (39/53). That edit then found the
  answer depending on the unnamed bridge in 25 of 26 questions. The gpt-oss study keeps its locked edit; this suggests
  its use tests may be uninterpretable, and that a separate all-layer round would be needed.

- **Round M2** (`studies/m2/`, pre-registered, on Llama-3.1-8B-Instruct): M1's result replicated with the edit fixed in
  advance. The answer depended on the unnamed bridge in 24 of 30 questions, including 10 of 11 outside the languages group,
  and the last third of the layers alone did nearly as well. The copying control was undecided, because on this model
  " Portugal" and " Portuguese" share a readout direction.

- **Round MG** (`studies/mg/`): the same test pre-registered for gpt-oss-20b, ready to run after the locked study
  (`studies/mg/RUN_MG.md`).

## What you see

- **Active mind** (green) talks to you. Each column is one word being chosen, from early layers at the bottom to the
  last layer at the top. A side list shows words a middle layer held strongly that the model has not said.
- **Dormant twin** (orange) has the same weights and stays idle until you use it.
  - **Remove / Push**: rewinds the twin to a chosen word and takes a word out of its state, or forces one in, at one layer.
    The result is compared with the twin's own untouched run and with four random nudges of the same size.
  - **Mirror**: copies the active mind's state into a twin that never saw your question. If the twin says the same word,
    that one state carried the whole thought. It can run live on every word.

**How to read it.** The map is a *logit lens*: each layer's state pushed through the model's own output layer. It shows
which words a state leans towards, not a transcript of thought, and early layers are mostly noise. "Shifted the odds"
means the effect was over 0.01 nats and more than twice that of the strongest random nudge. "Changed its next word"
means that, plus a different top word. In late layers, removing a word mostly just removes a rival for the next word.

## Install and run

Linux, with Python 3 (standard library only), git, cmake, a C++ compiler and curl:

```bash
sudo apt install git cmake build-essential curl
./mindtwin
```

On first start it fetches llama.cpp at a pinned commit and builds the engine (a few minutes). Then it looks for Ollama's
copy of gpt-oss-20b. If it cannot read that copy, it downloads gpt-oss-20b once (about 12 GB) from
`ggml-org/gpt-oss-20b-GGUF`. Stop Ollama's model first (`ollama stop gpt-oss:20b`) so the two don't share memory. The
monitor opens at `http://127.0.0.1:8765`.

**Working folder** (build, downloads, results): `--home`, else `$MINDTWIN_HOME`, else `/mnt/comfystorage/mindtwin` on a
machine with that drive, else `~/.local/share/mindtwin`.

| Option | Meaning |
|---|---|
| `--model F.gguf` | Another GGUF model. Only gpt-oss has been tried. |
| `--every N` | Watch every Nth layer (default 2; the last layer always). 1 watches all, slower. |
| `--ctx`, `--threads`, `--port` | Context length (4096), CPU threads (half the cores), port (8765). |
| `--no-browser` | Don't open a browser tab. |

It runs on the CPU, so it is slower than Ollama, and it pauses briefly during each poke. The server listens only on
127.0.0.1 and refuses requests whose host or origin is not its own, so other websites cannot drive it through your
browser.

## Testbed

```bash
./testbed dev        # practice questions: checks the instrument and picks how to put the questions
./testbed confirm    # held-back questions; counts once
./testbed report     # rebuild the report from saved results
```

The questions are two-hop questions whose middle step ("bridge") is never named. Practice uses elements and animals;
the held-back set uses capitals, currencies and authors. Erasing a word projects its output direction out of every
question token in the first two thirds of the model. Each bridge is compared with four decoys from the same group.

| ID | Prediction |
|---|---|
| I1–I3 | Instrument checks: the lens reproduces the model's output; a sham poke changes nothing; when the question names the bridge, erasing it hurts the answer more than erasing a decoy |
| P1 | Present: a bridge reads more strongly in its own question than in the four where it is a decoy |
| P2 | Used: erasing the bridge hurts the answer more than erasing any of its four decoys |
| P3 | Not just similarity: erasing the bridge hurts the two-hop answer more than it hurts copying the same answer word |
| P4 | The live page's poke verdict rarely raises a false alarm on decoy words |
| P5 | Mirroring one middle-layer state into a blank twin is enough to give the answer, before the last layer |

The lines, the verdict rule (Wilson 95 % interval: SUPPORTED, CONTRADICTED or UNDECIDED, nothing else) and the known
limits are in [`PREREG.md`](PREREG.md). Before every run, `testbed` checks the four locked files (`PREREG.md`,
`questions.json`, `testbed`, `engine.cpp`) against `MANIFEST.sha256`. `confirm` refuses to start unless the dev run
passed I1 and I2, and it never runs twice.

`testbed` is one of the locked files, so it keeps its original default folder, `/mnt/comfystorage/mindtwin`. On any other
machine, pass the folder the monitor uses, e.g. `./testbed dev --home ~/.local/share/mindtwin`. Results go to
`<home>/results`.

## Tests

```bash
H=~/.local/share/mindtwin                       # the working folder, after the first ./mindtwin
pip install numpy $H/llama.cpp/gguf-py          # gguf from the same llama.cpp checkout
python3 tests/tiny.py $H/llama.cpp/models/ggml-vocab-gpt-2.gguf tiny.gguf
python3 tests/test_engine.py  $H/build/engine tiny.gguf    # twin, pokes, mirror, live page
python3 tests/test_probe.py   $H/build/engine tiny.gguf    # the testbed's erase and read commands
python3 tests/test_measure.py $H/build/engine tiny.gguf    # one whole measuring step
python3 tests/test_testbed.py $H/build/engine tiny.gguf    # verdicts on simulated models, resuming, locks
python3 tests/test_home.py                                  # working-folder default
python3 tests/test_download.py                              # model download address and checksum
```

`test_testbed.py` checks the analysis on simulated models where the truth is known. A real effect is found more than
90 % of the time, and with no effect, false claims stay under 5 %. It also checks that a broken lens and a noisy
instrument are caught.

## How it relates to the neuralese translator

The [neuralese translator](../neuralese-translator/) reads models that think in hidden vectors. It accepts a reading only
when the model's behaviour under intervention confirms it. mindtwin applies the same rule to an ordinary model that
reasons in text: a poke counts only if it beats four random nudges of the same size, and the testbed weighs every erased
bridge against decoys. The two share that rule, not code. mindtwin does not run the translator, and gpt-oss writes its
reasoning as text.

## Limits

- The map shows what each state leans towards, not what the model "thinks"; early layers are mostly noise.
- Erasing or pushing shows dependence on a *direction*, which related words share. It does not show how a step is
  computed.
- The test suite runs on a random-weight model. On gpt-oss-20b only informal use has happened so far.
- One author wrote the questions, code and predictions.

## Files

| File | What it is |
|---|---|
| `mindtwin` | Launcher: builds the engine, finds the model, serves the page |
| `engine.cpp` | llama.cpp engine: active, dormant and blank minds; JSON lines on stdin and stdout |
| `page.html` | The monitor page |
| `testbed`, `PREREG.md`, `questions.json`, `MANIFEST.sha256` | The pre-registered experiment and its lock |
| `make_questions.py` | Writes `questions.json` |
| `CMakeLists.txt` | Builds the engine against a llama.cpp checkout |
| `tests/` | The tests above |

Paper: [`papers/mindtwin/`](../papers/mindtwin/mindtwin-paper.md) ([PDF](../papers/mindtwin/mindtwin-paper.pdf)).
Changes: [`CHANGELOG.md`](CHANGELOG.md). Third-party software: [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).
Licence: as the rest of the repository ([`LICENSE`](../LICENSE)).
