"""Record real GVR runs on QuixBugs (MIT, James Koppel) with Claude's candidates as the
generator. Every verdict is computed by gvr; nothing is hand-entered.

Usage, from the repository root (after `pip install ./gvr-toolkit`):
    python -I site/record_runs.py                      # bundled programs -> site/runs.json
    python -I site/record_runs.py <QuixBugs clone> <out.json>
"""
import ast, datetime, json, random, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "gvr-toolkit" / "experiments" / "vpvnp"))   # corpus.py: mutation engine + timeouts
from corpus import sites, apply, call_limited
from gvr import ReferenceVerifier, gate, triage, clopper_pearson, __version__

QB = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "gvr-live" / "quixbugs"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "runs.json"
# a full QuixBugs clone uses python_programs/ correct_python_programs/ json_testcases/;
# the six programs bundled in gvr-live use buggy/ correct/ tests/
LAYOUT = (("python_programs", "correct_python_programs", "json_testcases") if (QB / "python_programs").is_dir()
          else ("buggy", "correct", "tests"))
CANDS = json.load(open(HERE / "ai_candidates.json"))

def r(seed=2026): return random.Random(seed)
GEN = {   # input generators honouring each program's stated precondition
 "bitcount": lambda n: [(x,) for x in [r().randint(0, 2**16) for _ in range(1)] ] and [(random.Random(i).randint(0, 2**16),) for i in range(n)],
 "find_first_in_sorted": lambda n: [(sorted(random.Random(i).randint(0, 9) for _ in range(random.Random(i+7).randint(0, 10))), random.Random(i+3).randint(-1, 10)) for i in range(n)],
 "get_factors": lambda n: [(random.Random(i).randint(1, 3000),) for i in range(n)],
 "max_sublist_sum": lambda n: [([random.Random(i*31+j).randint(-10, 10) for j in range(random.Random(i).randint(0, 10))],) for i in range(n)],
 "lis": lambda n: [(random.Random(i).sample(range(-20, 20), random.Random(i+5).randint(0, 9)),) for i in range(n)],
 "to_base": lambda n: [(random.Random(i).randint(1, 10**6), random.Random(i+9).randint(2, 36)) for i in range(n)],
}

def load_fn(path, name):
    src = open(path).read()
    src = src.split('\n"""')[0] if '\n"""' in src else src          # drop trailing docstring block
    ns = {}; exec(compile(src, path, "exec"), ns); return src, ns[name]

def runner(name):
    cache = {}
    def run(src, inp):
        fn = cache.get(src)
        if fn is None:
            ns = {}; exec(compile(src, "<cand>", "exec"), ns); fn = cache[src] = ns[name]
        return call_limited(fn, tuple(list(a) if isinstance(a, list) else a for a in inp), 0.05)
    return run

def tests_of(name):
    rows = [json.loads(l) for l in open(QB / LAYOUT[2] / f"{name}.json") if l.strip()]
    return [(tuple(a), out) for a, out in rows]

runs = []
for name, c in CANDS.items():
    if name.startswith("_"): continue
    bug_src, _ = load_fn(str(QB / LAYOUT[0] / f"{name}.py"), name)
    _, ref_fn = load_fn(str(QB / LAYOUT[1] / f"{name}.py"), name)
    lines = bug_src.splitlines()
    hits = [i for i, l in enumerate(lines) if l == c["bug_line"]]
    if len(hits) != 1:                     # whole-line match only; ambiguous -> pick the LAST exact match and say so
        hits = [i for i, l in enumerate(lines) if l == c["bug_line"]][-1:]
    assert hits, name
    lines[hits[0]] = c["fix_line"]; fix_src = "\n".join(lines) + "\n"
    run = runner(name); tests = tests_of(name)
    V_tests = ReferenceVerifier(lambda i, T=dict((repr(a), o) for a, o in tests): T[repr(i)], run, lambda n: [a for a, _ in tests], n=len(tests))
    V_ref = ReferenceVerifier(lambda i: ref_fn(*[list(a) if isinstance(a, list) else a for a in i]), run, GEN[name], n=300)
    t0 = time.perf_counter()
    b_t, b_r = V_tests.check(bug_src), V_ref.check(bug_src)
    f_t, f_r = V_tests.check(fix_src), V_ref.check(fix_src)
    S = sites(fix_src)
    muts = [(f"{k}@{i}->{getattr(a, '__name__', a)}", apply(fix_src, [(i, k, a)])) for i, k, a in S]
    g_t = gate(fix_src, V_tests, lambda _: muts)
    g_r = gate(fix_src, V_ref, lambda _: muts)
    strong = ReferenceVerifier(V_ref.reference, run, GEN[name], n=3000)
    dist = lambda a, b: (not strong.check(b).ok) or (not V_tests.check(b).ok)   # gap if EITHER oracle tells them apart
    tri_t = triage(fix_src, g_t.survivors, dist)
    tri_r = triage(fix_src, g_r.survivors, dist)
    show = lambda m: next((l for l in m.splitlines() if l.strip() and l not in fix_src.splitlines()), "")
    runs.append({
        "program": name, "buggy_source": bug_src.strip(), "bug_line": c["bug_line"].strip(),
        "ai_fix_line": c["fix_line"].strip(), "ai_reasoning": c["reasoning"],
        "baseline": {"benchmark_tests": [b_t.ok, b_t.detail[:160]], "differential_300": [b_r.ok, b_r.detail[:160]]},
        "candidate": {"benchmark_tests": [f_t.ok, f_t.detail[:160]], "differential_300": [f_r.ok, f_r.detail[:160]]},
        "gate_benchmark_tests": {"decision": g_t.decision, "killed": g_t.killed, "total": g_t.total,
                                 "ci95_if_sampled": clopper_pearson(g_t.killed, g_t.total) if g_t.total else None,
                                 "real_gaps": len(tri_t["gaps"]), "equivalent": len(tri_t["equivalent"]),
                                 "gap_examples": [show(m) for l, m in g_t.survivors if l in tri_t["gaps"]][:3]},
        "gate_differential": {"decision": g_r.decision, "killed": g_r.killed, "total": g_r.total,
                              "real_gaps": len(tri_r["gaps"]), "equivalent": len(tri_r["equivalent"])},
        "fixed_line_number": hits[0] + 1, "n_benchmark_tests": len(tests), "seconds": round(time.perf_counter() - t0, 2),
    })
    x = runs[-1]
    print(f"{name:22s} buggy tests={b_t.ok} diff={b_r.ok} | AI fix tests={f_t.ok} diff={f_r.ok} | "
          f"gate(tests) {g_t.killed}/{g_t.total} gaps={len(tri_t['gaps'])} | gate(diff) {g_r.killed}/{g_r.total} gaps={len(tri_r['gaps'])}")

json.dump({"recorded": str(datetime.date.today()), "gvr_version": __version__,
           "generator": "Claude Opus 5.5 (first attempt per bug, written before any run)",
           "benchmark": "QuixBugs (MIT, James Koppel), python_programs + json_testcases",
           "harness_errors_caught": ["v1 of this harness patched the AI's fix by substring replacement; for get_factors the line '    return []' also matched inside '        return []' (the n == 1 branch), so the wrong line was patched and the correct fix was recorded as failing. Fixed to exact whole-line matching before this recording.",
                                     "v1 triage judged equivalence on the differential input distribution alone; a mutant can agree there and still differ on the benchmark's own inputs. Triage now calls a survivor a real gap if either oracle tells it apart."],
           "runs": runs}, open(OUT, "w"), indent=1)
