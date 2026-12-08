"""Tests for gvr.cascade (0.4.0)."""
import itertools, random
from gvr import (Verdict, Verifier, MetamorphicVerifier, ReferenceVerifier, CascadeVerifier, Stage,
                 ratio_order, empirical_order, expected_cost)


def test_early_exit_and_stats():
    calls = []
    class Spy(Verifier):
        def __init__(self, name, ok): self.name, self.ok = name, ok
        def check(self, c): calls.append(self.name); return Verdict(self.ok, self.name)
    cas = CascadeVerifier([Stage(Spy("a", True), "a", 1.0, "units"), Stage(Spy("b", False), "b", 1.0, "ref"),
                           Stage(Spy("c", False), "c", 1.0, "data")])
    v = cas.check(0)
    assert not v.ok and "'b'" in v.detail and calls == ["a", "b"]      # c never runs
    assert [s.runs for s in cas.stages] == [1, 1, 0] and cas.stages[1].rejects == 1


def test_crash_rejects_and_says_so():
    class Boom(Verifier):
        def check(self, c): raise ZeroDivisionError("x")
    v = CascadeVerifier([Stage(Boom(), "boom", 1.0, "s1"), Stage(Boom(), "b2", 1.0, "s2")]).check(1)
    assert not v.ok and "errored" in v.detail


def test_single_source_warning():
    ok = MetamorphicVerifier([("t", lambda c: True)])
    one = CascadeVerifier([Stage(ok, "examples", 1, "reference"), Stage(ok, "typical", 1, "reference")])
    two = CascadeVerifier([Stage(ok, "examples", 1, "reference"), Stage(ok, "data", 1, "measurement")])
    assert "warning" in one.check(0).detail and "warning" not in two.check(0).detail


def test_ratio_rule_is_optimal_under_independence():
    rng = random.Random(3)
    for _ in range(20):
        n = 4; costs = [rng.uniform(0.1, 5) for _ in range(n)]; p = [rng.uniform(0.05, 0.9) for _ in range(n)]
        # exact expected cost for independent checks (every candidate here is wrong somewhere)
        def ec(order):
            tot, reach = 0.0, 1.0
            for i in order: tot += reach * costs[i]; reach *= 1 - p[i]
            return tot
        best = min(itertools.permutations(range(n)), key=ec)
        assert abs(ec(ratio_order(costs, p)) - ec(best)) < 1e-12


def test_empirical_order_beats_ratio_rule_when_checks_are_dependent():
    # stages 0 and 1 share a source: they catch exactly the same items; stage 2 is independent.
    costs = [1.0, 1.0, 3.0]
    catches = [{0, 1}] * 6 + [{2}] * 4
    rates = [sum(i in c for c in catches) / len(catches) for i in range(3)]
    r, e = ratio_order(costs, rates), empirical_order(costs, catches)
    assert expected_cost(e, costs, catches) < expected_cost(r, costs, catches)
    assert e.index(2) < max(e.index(0), e.index(1))   # the redundant twin is pushed behind the independent check


def test_reorder_from_catches():
    ref = ReferenceVerifier(lambda x: 2 * x, lambda c, x: c * x, lambda n: range(1, n + 1), n=5)
    cheap = MetamorphicVerifier([("sign", lambda c: c > 0)])
    cas = CascadeVerifier([Stage(ref, "reference", 10.0, "reference"), Stage(cheap, "sign", 0.1, "axiom")])
    names = cas.reorder(catches=[{"sign", "reference"}, {"reference"}])
    assert names == ["sign", "reference"]
    assert cas.check(-1).detail.startswith("rejected at stage 'sign'") and cas.check(2).ok
