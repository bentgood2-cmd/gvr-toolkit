"""Tests for the four modules added after the VP != VNP study (experiments/vpvnp)."""
import numpy as np
import pytest
from fractions import Fraction
from gvr import (ReferenceVerifier, MetamorphicVerifier, Verdict, Verifier, Generator, repair,
                 estimate_strength, clopper_pearson, probe_invariance, certify_affine,
                 ablate_relations)


# ---------------- strength
def test_clopper_pearson_edges():
    assert clopper_pearson(0, 50)[0] == 0.0 and clopper_pearson(50, 50)[1] == 1.0
    lo, hi = clopper_pearson(50, 50)
    assert 0.92 < lo < 0.94          # "killed all 50" means strength >= ~0.93, not 1.0


def test_estimate_strength_reports_interval_and_survivors():
    v = ReferenceVerifier(lambda x: x + 3, lambda c, x: x + c, lambda n: range(n), n=10)
    pop = [(f"c{d}", 3 + d) for d in (-2, -1, 1, 2)] + [("same", 3)]
    est = estimate_strength(3, v, pop, n=500, seed=1)
    assert est.ci[0] <= est.rate <= est.ci[1]
    assert all(lbl == "same" for lbl, _ in est.survivors) and est.survivors
    with pytest.raises(ValueError):
        estimate_strength(0, v, pop)  # red baseline


# ---------------- invariance
def test_probe_finds_sign_flip_that_local_mutation_misses():
    xs = np.array([-2, -1, 1, 3]); Phi = np.vander(xs, 3, increasing=True); c = np.array([1, -2, 1])
    class MagnitudeOnly(Verifier):
        def check(self, cand):
            return Verdict(bool((np.abs(Phi @ cand) == np.abs(Phi @ c)).all()))
    rep = probe_invariance(c, MagnitudeOnly(), [("negate", lambda v: -v), ("bump0", lambda v: v + [1, 0, 0])])
    assert rep.blind_to == ["negate"] and rep.sees == ["bump0"] and not rep.pins_up_to_library


def test_probe_reports_errors_instead_of_hiding_them():
    v = MetamorphicVerifier([("pos", lambda x: x > 0)])
    rep = probe_invariance(2, v, [("bad", lambda x: 1 / 0), ("id", lambda x: x)])
    assert rep.errored and rep.errored[0].startswith("bad: ZeroDivisionError") and rep.skipped == ["id"]


# ---------------- impossibility
def test_quickstart_out_of_reach_is_certified():
    # QUICKSTART family x + c, c in [-10, 10]; the reference x + 12 is unreachable.
    xs = list(range(5))
    cert = certify_affine([[1] for _ in xs], xs, [x + 12 for x in xs], box=10)
    assert cert.status == "IMPOSSIBLE" and cert.solution == [Fraction(12)]

    class G(Generator):
        def propose(self, b, ce): yield from range(-10, 11)
    v = ReferenceVerifier(lambda x: x + 12, lambda c, x: x + c, lambda n: xs, n=5)
    assert not repair(0, G(), v).fixed  # repair only learns "budget exhausted"


def test_certificate_is_one_sided():
    assert certify_affine([[1], [1]], [0, 0], [3, 4]).status == "IMPOSSIBLE"            # out of span
    assert certify_affine([[2], [2]], [0, 0], [1, 1]).status == "IMPOSSIBLE"            # needs c = 1/2
    assert certify_affine([[1], [1]], [0, 0], [3, 3], box=5).status == "UNDETERMINED"  # reachable
    dep = certify_affine([[1, 1], [2, 2]], [0, 0], [9, 18], box=3)                    # rank-deficient
    assert dep.status == "UNDETERMINED" and dep.rank == 1


# ---------------- spec gate
def test_ablation_localizes_a_vacuous_relation():
    rels = [("sorted", lambda f: f([3, 1, 2]) == sorted(f([3, 1, 2]))),
            ("vacuous", lambda f: len(f([3, 1, 2])) >= 0)]
    muts = [("rev", lambda a: sorted(a, reverse=True)), ("id", lambda a: list(a)), ("crash", lambda a: 1 / 0)]
    def executes(f):
        try:
            f([3, 1, 2]); return True
        except Exception:
            return False
    rep = ablate_relations(rels, muts, executes=executes)
    assert rep.pool == 2                       # the crashing mutant is not credited to any relation
    assert rep.kills["sorted"] == {"rev", "id"} and rep.unexercised == ["vacuous"]
    assert rep.unique == {"sorted": 2, "vacuous": 0}


# ---------------- LLM generator (0.3.0): driven by a fake model, no network
def test_llm_generator_uses_counterexamples_and_never_trusts_the_model():
    from gvr import LLMGenerator, ReferenceVerifier, repair, extract_code
    replies = iter(["I fixed it!\n```python\ndef f(x):\n    return x + 2\n```",   # wrong, claims success
                    "```python\ndef f(x):\n    return x + 3\n```"])
    seen = []
    def complete(system, messages):
        seen.append(messages[-1]["content"]); return next(replies)
    def run(src, x):
        ns = {}; exec(src, ns); return ns["f"](x)
    v = ReferenceVerifier(lambda x: x + 3, run, lambda n: range(n), n=10)
    res = repair("def f(x):\n    return x\n", LLMGenerator("f", "add three", complete), v, budget=5)
    assert res.fixed and res.tries == 2 and "x + 3" in res.candidate
    assert "A failing input: 0" in seen[1]          # the second prompt carries the verifier's counterexample
    assert extract_code("no code here") is None
