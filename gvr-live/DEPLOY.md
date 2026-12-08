# GVR Live: deploying the hosted demo

A model proposes fixes for six real QuixBugs bugs; gvr verifies them against the
benchmark tests and 300 comparisons with a correct version, gates them by mutation, and
streams every step to the browser. This is the live AI entry; the static site
(`Generate Verify Repair`) explains the method and replays the 8 Dec 2026 recording.

## Run it locally (2 minutes)

```bash
# from the archive root (the folder holding gvr-toolkit/ and gvr-live/)
python -m pip install "./gvr-toolkit[live]"
cd gvr-live
GVR_FAKE_MODEL=1 uvicorn server:app --port 8000        # no key: offline test model
ANTHROPIC_API_KEY=sk-... uvicorn server:app --port 8000 # live model calls
python -m pytest -q tests                              # 6 tests, no network needed
```

Open http://localhost:8000.

## Deploy (any host that runs a Docker container)

```bash
docker build -f gvr-live/Dockerfile -t gvr-live .
docker run -p 8080:8080 -e ANTHROPIC_API_KEY=sk-... gvr-live
```

Fly.io, Render, Railway, Google Cloud Run and a small VPS all work: point them at the
Dockerfile, set the environment variables below as secrets, and they give you an HTTPS
address. Use a domain you control so the link outlives any one host.

| Variable | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | (none) | Required for live runs. Without it the site serves the labelled recording. |
| `GVR_MODEL` | `claude-sonnet-5-5` | Model used as the generator. |
| `GVR_DAILY_CAP` | `150` | Live runs per day across all visitors; then the labelled recording is served. This bounds your spend. |
| `GVR_PER_IP_PER_HOUR` | `4` | Live runs per visitor per hour. |
| `GVR_ATTEMPTS` | `3` | Model attempts per run, each steered by the newest counterexample. |
| `GVR_SANDBOX_WORKERS` | `4` | Parallel sandbox processes for the gate. |

Each live run makes at most `GVR_ATTEMPTS` model calls (up to 1,200 output tokens each).
Check your plan's current pricing and set `GVR_DAILY_CAP` to what you are willing to spend
per day. When the cap is reached the page says so and shows the recording instead.

## What keeps it safe and honest

- Model code never runs in the server process. Each candidate and each mutant runs in
  its own child process with an empty environment (no API key), no site packages, CPU,
  memory, file-size and open-file limits, a per-call alarm and a wall-clock limit.
  Still run the container as the provided non-root user, with no other secrets mounted.
- Visitors cannot submit code: only the six bundled programs can be repaired.
- The model's own words are never trusted. Only the verifiers decide, and every page
  says which mode produced it: live, recorded (with the reason) or offline test model.

## For award entries

- Entries generally must stay live for months (the Webbys require mid-2027). Pick a host
  you will keep paying for, and keep `GVR_DAILY_CAP` set so a traffic spike cannot run up
  a bill; the site degrades to the labelled recording rather than going dark.
- Say plainly how AI is used: the model is the generator inside the product, and the
  toolkit and site were developed with an AI assistant. Both are stated on the site.
