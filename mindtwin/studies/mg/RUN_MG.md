# Running round MG on your laptop

Run this **after** the locked study (`./testbed dev`, then `./testbed confirm`). It uses the same engine build and the same
copy of gpt-oss, and it never touches the held-back questions.

**1. Get the round** (once it is merged), and the two Python packages the neighbourhood step needs:

```
cd /mnt/comfystorage/mindtwin && git clone https://github.com/bentgood2-cmd/gvr-toolkit.git
```
```
sudo apt install python3-pip python3-numpy
```
```
pip install --user --break-system-packages /mnt/comfystorage/mindtwin/llama.cpp/gguf-py
```

**2. Stop Ollama's model, then run everything with one command:**

```
ollama stop gpt-oss:20b
MINDTWIN_HOME=/mnt/comfystorage/mindtwin python3 gvr-toolkit/mindtwin/studies/mg/run_mg.py all
```

It reuses the engine already built in `/mnt/comfystorage/mindtwin` and finds Ollama's copy of gpt-oss. In order, it computes
the neighbourhoods (a few minutes), runs the 22 practice questions, then the 58 held-out questions, then prints the
verdicts. Expect several hours. Keep the laptop plugged in and awake. If it stops, run the same command again: it carries on
where it left off.

**3. Send back** the verdict table it prints, plus these files from `gvr-toolkit/mindtwin/studies/mg/`:
`results_mg_dev.jsonl`, `results_mg_heldout.jsonl`, `neighbours_mg.json`, `results_mg.json`.

If it stops with an error before any question runs (for example, the neighbourhood step cannot read the model file), send
the error. Nothing will have been measured, so it can be fixed and started again.
