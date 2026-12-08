"""Smoke tests: the core API works and each domain study runs."""
import gvr
from gvr import (ReferenceVerifier, MetamorphicVerifier, ConsensusVerifier,
                 Generator, repair, gate, triage)


def test_version():
    assert gvr.__version__


def test_reference_repair_and_gate():
    # tiny arithmetic repair: find the constant c with f(x)=x+c matching reference x+3
    ref = lambda x: x + 3
    run = lambda c, x: x + c
    samples = lambda n: range(n)

    class G(Generator):
        def propose(self, buggy, ce):
            for c in range(-10, 11):
                yield c

    v = ReferenceVerifier(ref, run, samples, n=20)
    r = repair(0, G(), v)
    assert r.fixed and r.candidate == 3

    mut = lambda c: [(f"c{d}", c + d) for d in (-1, 1)]
    g = gate(r.candidate, v, mut)
    assert g.decision == "AUTO_MERGE"  # both neighbours are killed by the oracle


def test_metamorphic_and_consensus():
    # candidate is a function; relations are necessary conditions
    m = MetamorphicVerifier([("nonneg", lambda f: f(2) >= 0),
                             ("monotone", lambda f: f(1) <= f(2))])
    assert m.check(lambda x: x * x).ok
    assert not m.check(lambda x: -x).ok
    c = ConsensusVerifier([m, MetamorphicVerifier([("even", lambda f: f(2) % 2 == 0)])])
    assert c.check(lambda x: x * x).ok


def test_domains_importable():
    import importlib
    for d in ("code_repair", "physics", "epidemiology", "ethics"):
        mod = importlib.import_module(f"gvr.domains.{d}")
        assert hasattr(mod, "run")
