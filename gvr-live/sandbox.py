"""Run untrusted (model-written) code in a resource-limited child process.

The parent never executes a candidate. A child gets, on stdin, a list of sources and a
list of inputs; it runs every (source, input) pair under a per-call alarm and prints the
outputs as JSON. The child has an empty environment (no API key), no site packages,
CPU / memory / file-size / open-file limits, a wall-clock limit, and a scratch directory.
For a public deployment also run the whole server in a container (see DEPLOY.md).
"""
from __future__ import annotations
import json, os, resource, subprocess, sys, tempfile

CHILD = r'''
import json, signal, sys
class _T(Exception): pass
def _h(s, f): raise _T()
signal.signal(signal.SIGALRM, _h)
job = json.loads(sys.stdin.read())
out = []
for src in job["sources"]:
    row = []
    try:
        ns = {"__name__": "candidate"}
        signal.setitimer(signal.ITIMER_REAL, 0.5)
        exec(compile(src, "<candidate>", "exec"), ns)
        signal.setitimer(signal.ITIMER_REAL, 0)
        fn = ns[job["name"]]
    except BaseException as e:
        signal.setitimer(signal.ITIMER_REAL, 0)
        out.append([["err", "does not load: " + type(e).__name__]] * len(job["inputs"])); continue
    for args in job["inputs"]:
        try:
            signal.setitimer(signal.ITIMER_REAL, job["per_call"])
            r = fn(*[list(a) if isinstance(a, list) else a for a in args])
            signal.setitimer(signal.ITIMER_REAL, 0)
            row.append(["ok", r])
        except _T:
            row.append(["err", "timed out"]); break          # any error already fails the check: stop early
        except BaseException as e:
            signal.setitimer(signal.ITIMER_REAL, 0)
            row.append(["err", type(e).__name__ + ": " + str(e)[:80]]); break
    out.append(row)
sys.stdout.write(json.dumps(out, default=repr))
'''


def _limits():
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
    resource.setrlimit(resource.RLIMIT_AS, (768 << 20, 768 << 20))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
    os.setsid()


def _run_one(name, src, inputs, per_call, wall):
    job = json.dumps({"name": name, "sources": [src], "inputs": inputs, "per_call": per_call})
    with tempfile.TemporaryDirectory() as tmp:
        try:
            p = subprocess.run([sys.executable, "-I", "-S", "-c", CHILD], input=job, capture_output=True,
                               text=True, timeout=wall, cwd=tmp, env={}, preexec_fn=_limits)
        except subprocess.TimeoutExpired:
            return [["err", "exceeded the sandbox time limit"]]
    try:
        return json.loads(p.stdout)[0] if p.returncode == 0 else [["err", f"sandbox process died (exit {p.returncode})"]]
    except (ValueError, IndexError):
        return [["err", "sandbox produced no readable output"]]


def run_many(name: str, sources: list, inputs: list, per_call: float = 0.1, wall: float = 20.0) -> list:
    """Outputs per source: ``[["ok", value] | ["err", message], ...]``.

    Each source runs in its OWN child process, so one runaway or malicious source cannot
    crash, slow or tamper with the others (an earlier batched version let one crashing
    mutant mark a whole batch as killed). A row stops at the first error: an error
    already fails any check, so a shorter row is a failed one."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=int(os.environ.get("GVR_SANDBOX_WORKERS", "4"))) as ex:
        return list(ex.map(lambda s: _run_one(name, s, inputs, per_call, wall), sources))
