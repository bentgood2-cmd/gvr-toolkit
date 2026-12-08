"""Property-based tests for gvr.limits: invariants that must hold for every formula, not just chosen cases.

Formulas are random sums of power-law terms c * prod(x_i ** e_i) over 2 to 5 parameters with random ranges.
"""
import math

import pytest

hyp = pytest.importorskip("hypothesis")
from hypothesis import HealthCheck, assume, given, settings, strategies as st  # noqa: E402

from gvr import Param, check_limits, mechanical_limits  # noqa: E402

EXPS = [-2.0, -1.0, -0.5, 0.5, 1.0, 2.0]
SETTINGS = settings(max_examples=150, deadline=None, suppress_health_check=[HealthCheck.too_slow])


@st.composite
def problems(draw, min_terms=1, max_terms=3):
    n = draw(st.integers(2, 5))
    names = [f"x{i}" for i in range(n)]
    params = []
    for nm in names:
        lo = draw(st.floats(0.01, 10))
        hi = lo * draw(st.floats(1.5, 10))
        params.append(Param(nm, (lo, hi), (lo / 10, hi * 10), dimensionless=draw(st.booleans())))
    terms = []
    for _ in range(draw(st.integers(min_terms, max_terms))):
        c = draw(st.floats(0.1, 10))
        used = draw(st.lists(st.sampled_from(names), min_size=1, max_size=n, unique=True))
        terms.append((c, {u: draw(st.sampled_from(EXPS)) for u in used}))
    return params, terms


def formula(terms):
    def f(p):
        return sum(c * math.prod(p[k] ** e for k, e in t.items()) for c, t in terms)
    return f


def labels(params, infinities=False):
    return [l.label for l in mechanical_limits(params, infinities)]


@SETTINGS
@given(problems(), st.booleans())
def test_correct_answer_always_passes(prob, inf):
    params, terms = prob
    f = formula(terms)
    rep = check_limits(f, f, params, limits=mechanical_limits(params, inf))
    assert rep.ok and not rep.failed


@SETTINGS
@given(problems())
def test_equivalent_rewrite_passes(prob):
    params, terms = prob
    f = formula(terms)
    g = lambda p: math.exp(math.log(f(p)))          # same value, different evaluation path  # noqa: E731
    assert check_limits(g, f, params).ok


@SETTINGS
@given(problems(), st.floats(1e-3, 1e3))
def test_common_scale_never_changes_the_verdict(prob, c):
    params, terms = prob
    f = formula(terms)
    wrong = lambda p: 1.7 * f(p) + 0.0                # noqa: E731
    a = check_limits(wrong, f, params)
    b = check_limits(lambda p: c * wrong(p), lambda p: c * f(p), params)
    assert a.failed == b.failed and a.passed == b.passed and a.skipped == b.skipped


@SETTINGS
@given(problems(), st.floats(0.002, 10).filter(lambda k: abs(k - 1) > 2e-3))
def test_constant_factor_error_fails_every_checked_limit(prob, k):
    params, terms = prob
    f = formula(terms)
    rep = check_limits(lambda p: k * f(p), f, params)
    assert not rep.ok
    assert not rep.passed                              # every limit that could be checked failed
    assert set(rep.failed) | set(rep.skipped) == set(labels(params))


@SETTINGS
@given(problems(), st.floats(-4e-4, 4e-4))
def test_constant_factor_within_tolerance_passes(prob, d):
    params, terms = prob
    f = formula(terms)
    assert check_limits(lambda p: (1 + d) * f(p), f, params).ok


@SETTINGS
@given(st.integers(2, 5), st.floats(0.1, 10), st.floats(0.1, 10),
       st.sampled_from([0.5, 1.0, 2.0]), st.sampled_from([-1.0, 0.5, 1.0, 2.0]), st.floats(0.01, 10))
def test_dropping_an_independent_term_is_caught_at_its_zero_limit(n, a, b, p, q, lo):
    # f = a*x0**p + b*x1**q; dropping the x1 term leaves a*x0**p, which vanishes as x0 -> 0 while b*x1**q stays.
    params = [Param(f"x{i}", (lo, lo * 3)) for i in range(n)]
    f = lambda v: a * v["x0"] ** p + b * v["x1"] ** q   # noqa: E731
    dropped = lambda v: a * v["x0"] ** p                 # noqa: E731
    rep = check_limits(dropped, f, params)
    assert not rep.ok and "x0->0" in rep.failed


@SETTINGS
@given(problems(), st.data())
def test_unknown_limits_are_never_passed_and_outcomes_partition(prob, data):
    params, terms = prob
    f = formula(terms)
    all_labels = labels(params, infinities=True)
    known = data.draw(st.lists(st.sampled_from(all_labels), unique=True))
    rep = check_limits(f, {k: f for k in known}, params, limits=mechanical_limits(params, True))
    groups = [rep.passed, rep.failed, rep.unchecked, rep.skipped]
    flat = [x for g in groups for x in g]
    assert sorted(flat) == sorted(all_labels) and len(flat) == len(set(flat))
    assert set(rep.unchecked) == set(all_labels) - set(known)
    assert not set(rep.passed) & set(rep.unchecked)


@SETTINGS
@given(problems(), st.floats(0.3, 3))
def test_constraint_is_never_violated(prob, ratio):
    params, terms = prob
    f = formula(terms)
    cons = lambda p: p["x0"] < ratio * p["x1"]         # noqa: E731
    seen = []

    def spy(p):
        seen.append(dict(p))
        return f(p)
    check_limits(spy, f, params, limits=mechanical_limits(params, True), constraint=cons)
    assert all(cons(p) for p in seen)


@SETTINGS
@given(problems(), st.sampled_from(["nan", "inf", "raise", "none"]))
def test_bad_candidate_values_fail_and_reports_are_deterministic(prob, kind):
    params, terms = prob
    f = formula(terms)

    def bad(p):
        if kind == "raise":
            raise ZeroDivisionError
        return {"nan": float("nan"), "inf": float("inf"), "none": None}[kind]
    rep = check_limits(bad, f, params)
    assume(rep.passed or rep.failed)                   # at least one limit was evaluable
    assert not rep.ok and not rep.passed
    r1, r2 = check_limits(lambda p: 1.01 * f(p), f, params), check_limits(lambda p: 1.01 * f(p), f, params)
    assert (r1.failed, r1.passed, r1.counterexample) == (r2.failed, r2.passed, r2.counterexample)


@SETTINGS
@given(problems(), st.integers(1, 8))
def test_every_draw_is_evaluated(prob, draws):
    params, terms = prob
    f = formula(terms)
    calls = []

    def spy(p):
        calls.append(1)
        return f(p)
    rep = check_limits(spy, f, params, draws=draws)
    assert rep.ok and len(calls) == draws * len(rep.passed)
