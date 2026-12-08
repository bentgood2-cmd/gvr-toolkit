"""Tests for gvr.limits (0.5.0): mechanical limit checks (experiments/fused_oracle, Study 7)."""
import math

from gvr import (CascadeVerifier, LimitVerifier, Param, Stage, check_limits, mechanical_limits)

# Study 6, problem B24: L-shaped pair of rods, maximum angular speed after release.
P = [Param('M1', (0.5, 5), (0.01, 100)), Param('L1', (0.2, 2), (0.01, 10)),
     Param('M2', (0.5, 5), (0.01, 100)), Param('L2', (0.2, 2), (0.01, 10)),
     Param('g', (9.78, 9.83), (1.6, 25))]


def ref(p):
    M1, L1, M2, L2, g = p['M1'], p['L1'], p['M2'], p['L2'], p['g']
    I = M1 * L1 ** 2 / 3 + M2 * (L1 ** 2 + L2 ** 2 / 3)
    h = math.hypot(M1 * L1 / 2 + M2 * L1, M2 * L2 / 2)       # mass times centre-of-mass distance
    return math.sqrt(2 * g * h / I)


def haiku(p):   # the real wrong answer: drops rod 2's sideways offset
    M1, L1, M2, L2, g = p['M1'], p['L1'], p['M2'], p['L2'], p['g']
    return math.sqrt(2 * g * L1 * (M1 / 2 + M2) / (M1 * L1 ** 2 / 3 + M2 * (L1 ** 2 + L2 ** 2 / 3)))


def rewritten(p):  # a correct answer in another form
    M1, L1, M2, L2, g = p['M1'], p['L1'], p['M2'], p['L2'], p['g']
    return math.sqrt(3 * g * math.sqrt(L1 ** 2 * (M1 + 2 * M2) ** 2 + M2 ** 2 * L2 ** 2)
                     / (L1 ** 2 * (M1 + 3 * M2) + M2 * L2 ** 2))


def test_mechanical_limits_lists_every_zero_and_dimensional_infinity():
    labels = [l.label for l in mechanical_limits(P)]
    assert labels == ['M1->0', 'L1->0', 'M2->0', 'L2->0', 'g->0']
    with_inf = [l.label for l in mechanical_limits(P + [Param('theta', (0.1, 1), dimensionless=True)],
                                                   infinities=True)]
    assert 'g->inf' in with_inf and 'theta->0' in with_inf and 'theta->inf' not in with_inf


def test_hand_chosen_limits_pass_the_real_error_and_mechanical_ones_catch_it():
    stated = [l for l in mechanical_limits(P) if l.param in ('M2', 'L2')]
    assert check_limits(haiku, ref, P, limits=stated).ok                 # what Study 6 saw
    rep = check_limits(haiku, ref, P)
    assert not rep.ok and {'M1->0', 'L1->0'} <= set(rep.failed)
    assert rep.counterexample is not None


def test_correct_answer_in_another_form_passes_everything():
    rep = check_limits(rewritten, ref, P, limits=mechanical_limits(P, infinities=True))
    assert rep.ok and not rep.failed and not rep.unchecked


def test_known_reduced_answers_without_a_reference():
    # M2 -> 0 leaves a uniform rod pivoted at its end: omega = sqrt(3 g / L1).
    known = {'M2->0': lambda p: math.sqrt(3 * p['g'] / p['L1'])}
    rep = check_limits(haiku, known, P)
    assert rep.ok and rep.passed == ['M2->0']                       # the one known limit cannot see it
    assert set(rep.unchecked) == {'M1->0', 'L1->0', 'L2->0', 'g->0'}
    # M1 -> 0: a massless arm L1 carrying a rod of length L2 bent at right angles.
    known['M1->0'] = lambda p: math.sqrt(6 * p['g'] * math.hypot(p['L1'], p['L2'] / 2)
                                         / (3 * p['L1'] ** 2 + p['L2'] ** 2))
    rep = check_limits(haiku, known, P)
    assert not rep.ok and rep.failed == ['M1->0']


def test_constraint_skips_limits_it_rules_out():
    Q = [Param('R', (1.5, 3), (0.5, 10)), Param('r', (0.1, 0.5), (0.01, 1))]
    f = lambda p: p['R'] ** 2 - p['r'] ** 2
    rep = check_limits(f, f, Q, limits=mechanical_limits(Q, infinities=True),
                       constraint=lambda p: p['r'] < p['R'])
    assert rep.ok and 'r->inf' in rep.skipped and 'R->0' in rep.skipped


def test_undefined_or_crashing_candidate_fails():
    assert not check_limits(lambda p: float('nan'), ref, P).ok
    assert not check_limits(lambda p: 1 / 0, ref, P).ok


def test_verifier_in_a_cascade():
    lv = LimitVerifier(ref, P)
    cas = CascadeVerifier([Stage(lv, 'limits', 1.0, 'limits')], min_sources=1)
    assert cas.check(rewritten).ok
    v = cas.check(haiku)
    assert not v.ok and 'M1->0' in v.detail
    partial = LimitVerifier({'M2->0': lambda p: math.sqrt(3 * p['g'] / p['L1'])}, P).check(rewritten)
    assert partial.ok and 'unchecked' in partial.detail
