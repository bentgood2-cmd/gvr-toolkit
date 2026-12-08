"""Mechanical limit checks.

A limit check takes one parameter of a problem to an extreme and compares the candidate with the known
answer of the simpler problem that is left. Study 7 (experiments/fused_oracle) found that limits chosen
by hand tend to remove the part a problem adds, which is where its errors are: on 300 planted dropped
terms in problems that have hand-chosen limits, those limits caught 61 %, fewer than the same number of
limits drawn at random (75 %), while taking every parameter to zero caught 98 %, with no false alarm on 725
correct answers. This module makes the mechanical choice the default.

Candidates and expected values are plain callables taking a ``{name: value}`` point, so no computer
algebra is needed. The expected value is either a reference (one callable for every limit) or a mapping
from limit label to the known answer of each reduced problem; a limit with no known answer is reported as
unchecked, never passed.

    >>> from gvr import Param, check_limits
    >>> P = [Param('L', (0.2, 2)), Param('g', (9.7, 9.9))]
    >>> rod = lambda p: (3 * p['g'] / p['L']) ** 0.5
    >>> check_limits(rod, rod, P).ok
    True
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple, Union

from .core import Verdict, Verifier

__all__ = ["Param", "Limit", "LimitReport", "mechanical_limits", "check_limits", "LimitVerifier"]

Point = Dict[str, float]
Fn = Callable[[Point], float]


@dataclass(frozen=True)
class Param:
    """A problem parameter.

    Attributes:
        name: the name used in points.
        typical: range the other parameters are drawn from while one is at its extreme.
        full: the widest meaningful range; its upper end sets the infinite extreme (default: typical).
        dimensionless: angles, ratios, coefficients. They get no infinite limit, which is rarely physical.
    """
    name: str
    typical: Tuple[float, float]
    full: Optional[Tuple[float, float]] = None
    dimensionless: bool = False


@dataclass(frozen=True)
class Limit:
    """One parameter taken to ``"0"`` or ``"inf"``."""
    param: str
    target: str

    @property
    def label(self) -> str:
        return f"{self.param}->{self.target}"


@dataclass
class LimitReport:
    """Outcome of :func:`check_limits`.

    ``ok`` is true when no checked limit failed, which includes the case where nothing could be checked:
    look at ``passed`` too (:class:`LimitVerifier` rejects a candidate when ``passed`` is empty).
    ``unchecked`` lists limits with no known answer and ``skipped`` those the constraint or an undefined
    expected value ruled out; neither counts as a pass. A candidate computed in plain floats can still
    underflow to 0 inside itself; compute with mpmath where values may leave the float range.
    """
    ok: bool
    passed: List[str] = field(default_factory=list)
    failed: List[str] = field(default_factory=list)
    unchecked: List[str] = field(default_factory=list)
    skipped: List[str] = field(default_factory=list)
    counterexample: Optional[Dict[str, Any]] = None


def mechanical_limits(params: Sequence[Param], infinities: bool = False) -> List[Limit]:
    """Every parameter to zero, and with ``infinities`` every dimensional parameter to infinity.

    Study 7: zeros alone caught 97.6 % of planted dropped terms; infinities added 0.3 points at almost
    twice the number of limits, so they are off by default.
    """
    out = [Limit(p.name, "0") for p in params]
    if infinities:
        out += [Limit(p.name, "inf") for p in params if not p.dimensionless]
    return out


def _call(f: Fn, point: Point) -> Optional[Any]:
    """The value of f at point, or None if it is undefined: an exception, NaN, infinite, or complex with a
    nonzero imaginary part (numpy complex included). The value keeps its own type, so an mpmath result too
    small or large for a float is not rounded to 0 or infinity (audit fixes)."""
    try:
        v = f(dict(point))
    except (ArithmeticError, ValueError, TypeError):
        return None
    if v is None or isinstance(v, bool):
        return None
    try:
        if hasattr(v, "imag"):
            if v.imag != 0:
                return None
            v = v.real
        if v != v or abs(v) == float("inf"):
            return None
        float(v)  # must be a real number
    except (ArithmeticError, ValueError, TypeError):
        return None
    return v


def _extreme(p: Param, target: str, eps: float) -> float:
    if target == "0":
        return (p.typical[0] or 1.0) * eps
    if target == "inf":
        return (p.full or p.typical)[1] / eps
    raise ValueError(f"unknown target {target!r}; use '0' or 'inf'")


def _deviation(a: Any, e: Any, b: Any) -> float:
    """How far a candidate value a is from the expected e: |a/e - 1|, or, where e is exactly 0, the
    candidate's size relative to its size b at the point's typical base. inf when undefined or overflowing."""
    try:
        if e == 0:
            if b is None:
                return math.inf
            if b == 0:
                return 0.0 if a == 0 else math.inf
            d = abs(a) / abs(b)
        else:
            d = abs(a / e - 1)
        d = float(d)
    except (ArithmeticError, ValueError, TypeError):
        return math.inf
    return d if math.isfinite(d) else math.inf


def _converging(candidate: Fn, exp_fn: Fn, base: Point, b: Any, lim: Limit, p: Param, d1: float,
                confirm_eps: float, tol: float, shrink: float,
                constraint: Optional[Callable[[Point], bool]]) -> bool:
    """True if the first deviation is finite and, at the more extreme value, the deviation is within tol
    or has shrunk to at most shrink * d1. An undefined value at the second point cannot confirm."""
    if not math.isfinite(d1):
        return False
    pt = dict(base)
    pt[lim.param] = _extreme(p, lim.target, confirm_eps)
    if constraint is not None and not constraint(pt):
        return False
    e, a = _call(exp_fn, pt), _call(candidate, pt)
    if e is None or a is None:
        return False
    d2 = _deviation(a, e, b)
    return d2 <= tol or d2 <= shrink * d1


def check_limits(candidate: Fn, expected: Union[Fn, Mapping[str, Fn]], params: Sequence[Param],
                 limits: Optional[Sequence[Limit]] = None, constraint: Optional[Callable[[Point], bool]] = None,
                 draws: int = 5, tol: float = 1e-3, eps: float = 1e-7, seed: int = 0,
                 confirm_eps: Optional[float] = None, shrink: float = 0.5) -> LimitReport:
    """Check ``candidate`` in each limit (default: :func:`mechanical_limits`).

    For each limit, ``draws`` points are drawn with the other parameters in their typical ranges and the
    limit's parameter at ``eps`` times the bottom of its typical range (zero) or the top of its full range
    over ``eps`` (infinity). Points that break ``constraint`` or where the expected value is undefined are
    not used; a limit with no usable point is skipped. The candidate fails a limit if it is undefined at a
    point or its ratio to the expected value differs from 1 by more than ``tol``; where the expected value
    is exactly zero, the candidate must be below ``tol`` times its own size at the point's typical base.

    ``expected`` is a reference callable, or a mapping from limit label (``"M2->0"``) to the known answer
    of that reduced problem, evaluated at the same point (its leading behaviour in that limit).

    A known answer that is right only to leading order can fail where the limit converges slowly
    (a logarithm, a square root, a small fractional power): at ``eps`` the neglected terms may still
    exceed ``tol``. In Study 8 every false alarm from a correct leading behaviour came from such a
    limit; check those limits by hand, or pass a smaller ``eps``.

    ``confirm_eps`` (off by default; 0 < confirm_eps < eps) re-checks each failing point, including points
    whose expected value is exactly zero, at a second, more extreme value, and lets it pass if the deviation
    there is within ``tol`` or has fallen to at most ``shrink`` (0 < shrink < 1) times its first value, as it
    does when a right leading behaviour converges slowly. An undefined or overflowing value never passes. The
    rule cannot tell a slowly converging right answer from a wrong one whose deviation happens to shrink.
    Study 9 (1,000 random formulas per family): with power-law corrections it cut false alarms from 331 to 9
    but let through 4.5 % of constant-factor errors (some 23 % off); with fast corrections it changed
    nothing; with logarithms it removed no false alarm and let through 9 % of constant-factor errors, so it
    hurts there. A logarithmic limit needs its known answer to include the constant term
    (``L*(log(h/x) + c)``), not just the leading one.
    """
    if confirm_eps is not None and not 0 < confirm_eps < eps:
        raise ValueError(f"confirm_eps must be more extreme than eps: 0 < confirm_eps < {eps}")
    if not 0 < shrink < 1:
        raise ValueError("shrink must lie strictly between 0 and 1")
    by_name = {p.name: p for p in params}
    limits = list(limits) if limits is not None else mechanical_limits(params)
    if not callable(expected):
        unknown = set(expected) - {lim.label for lim in limits}
        if unknown:
            raise ValueError(f"known answers for limits not being checked: {sorted(unknown)}")
    rep = LimitReport(ok=True)
    for j, lim in enumerate(limits):
        if callable(expected):
            exp_fn: Optional[Fn] = expected
        else:
            exp_fn = expected.get(lim.label)
        if exp_fn is None:
            rep.unchecked.append(lim.label)
            continue
        p = by_name[lim.param]
        rng = random.Random(seed * 1000 + j)
        used, failed_at = 0, None
        for _ in range(100 * draws):
            if used == draws or failed_at is not None:
                break
            base = {q.name: rng.uniform(*q.typical) for q in params}
            if constraint is not None and not constraint(base):
                continue
            pt = dict(base)
            pt[lim.param] = _extreme(p, lim.target, eps)
            if constraint is not None and not constraint(pt):
                continue
            e = _call(exp_fn, pt)
            if e is None:
                continue
            used += 1
            a = _call(candidate, pt)
            if a is None:
                failed_at = pt
                continue
            b = _call(candidate, base) if e == 0 else None
            d1 = _deviation(a, e, b)
            if d1 > tol and not (confirm_eps is not None and
                                 _converging(candidate, exp_fn, base, b, lim, p, d1, confirm_eps, tol, shrink,
                                             constraint)):
                failed_at = pt
        if failed_at is not None:
            rep.failed.append(lim.label)
            if rep.counterexample is None:
                rep.counterexample = {"limit": lim.label, "point": failed_at}
        elif used == 0:
            rep.skipped.append(lim.label)
        else:
            rep.passed.append(lim.label)
    rep.ok = not rep.failed
    return rep


class LimitVerifier(Verifier):
    """A :class:`~gvr.core.Verifier` running :func:`check_limits`, for use alone or as a cascade stage.

    Its source of truth is the known answers of the reduced problems (or the reference that supplies
    them), so give it a source other than "reference" in a cascade only when it does not use one.
    """
    tier = "limits"

    def __init__(self, expected: Union[Fn, Mapping[str, Fn]], params: Sequence[Param], **kwargs: Any):
        self.expected, self.params, self.kwargs = expected, list(params), kwargs

    def check(self, candidate: Any) -> Verdict:
        r = check_limits(candidate, self.expected, self.params, **self.kwargs)
        notes = []
        if r.unchecked:
            notes.append(f"unchecked (no known answer): {', '.join(r.unchecked)}")
        if r.skipped:
            notes.append(f"skipped: {', '.join(r.skipped)}")
        tail = ("; " + "; ".join(notes)) if notes else ""
        if r.ok and not r.passed:
            return Verdict(False, f"no limit could be checked{tail}")
        if r.ok:
            return Verdict(True, f"passed {len(r.passed)} limit(s){tail}")
        return Verdict(False, f"failed limit(s) {', '.join(r.failed)}{tail}", r.counterexample)
