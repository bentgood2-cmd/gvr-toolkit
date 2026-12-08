"""End-to-end tests for GVR live, using the offline model (no network, no key)."""
import json, os
os.environ["GVR_FAKE_MODEL"] = "1"
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fastapi.testclient import TestClient
import server
from sandbox import run_many

client = TestClient(server.app)

def events(program):
    out = []
    with client.stream("GET", f"/api/repair?program={program}") as r:
        for line in r.iter_lines():
            if line.startswith("data: "):
                out.append(json.loads(line[6:]))
    return out

def test_full_pipeline_matches_recording():
    ev = events("max_sublist_sum")
    steps = [e["step"] for e in ev]
    assert steps == ["start", "baseline", "proposal", "verdict", "gate_start", "gate", "gate", "done"]
    assert ev[0]["mode"] == "offline" and ev[1]["tests"][0] is False
    gates = {e["verifier"]: e for e in ev if e["step"] == "gate"}
    assert gates["benchmark tests"]["real_gaps"] == 1 and gates["300 comparisons"]["killed"] == gates["300 comparisons"]["total"]

def test_sandbox_isolates_each_source():
    hog = "def f(x):\n    a = []\n    while True: a.append('x' * 10**6)\n"
    loop = "def f(x):\n    while True: pass\n"
    good = "def f(x):\n    return x + 1\n"
    rows = run_many("f", [hog, loop, good], [[1], [2]])
    assert rows[0][0][0] == "err" and rows[1][0][0] == "err"
    assert rows[2] == [["ok", 2], ["ok", 3]]          # one runaway source cannot spoil another

def test_sandbox_has_no_secrets():
    os.environ["ANTHROPIC_API_KEY"] = "sk-test-not-real"
    try:
        rows = run_many("f", ["import os\ndef f():\n    return os.environ.get('ANTHROPIC_API_KEY')\n"], [[]])
        assert rows[0] == [["ok", None]]
    finally:
        del os.environ["ANTHROPIC_API_KEY"]

def test_unknown_program_rejected():
    assert client.get("/api/repair?program=../../etc/passwd").status_code == 404

def test_recorded_mode_without_a_key_is_labelled():
    os.environ.pop("GVR_FAKE_MODEL"); os.environ.pop("ANTHROPIC_API_KEY", None)
    try:
        ev = events("to_base")
        assert ev[0]["mode"] == "recorded" and "no model key" in ev[0]["why"] and ev[-1]["step"] == "done"
    finally:
        os.environ["GVR_FAKE_MODEL"] = "1"

def test_rate_limit_falls_back_to_recorded():
    server._hits.clear(); server._day["runs"] = 0
    allowed = [server._allow("9.9.9.9")[0] for _ in range(server.PER_IP_PER_HOUR + 2)]
    assert allowed == [True] * server.PER_IP_PER_HOUR + [False, False]
    server._day["runs"] = server.DAILY_CAP
    assert server._allow("8.8.8.8") == (False, "today's live budget is used up")
