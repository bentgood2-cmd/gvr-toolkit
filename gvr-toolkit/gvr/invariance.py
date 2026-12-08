"""Invariance probe: which *structured* transformations of a candidate does a verifier
fail to see?

A verifier pins an answer only up to its invariance group: any transformation that
leaves every check unchanged maps an accepted candidate to another accepted one. Local
mutation (``gate``) explores a small neighbourhood and misses far-away members of the same
orbit -- a sign flip, a rotation. This probe applies a library of whole-candidate
transformations and reports which ones the verifier is blind to.

Evidence (``experiments/vpvnp``, C3): on a magnitude-only verifier the local gate said
AUTO_MERGE in 200/200 instances while the probe found the sign-flip survivor in 200/200;
on the shipped physics domain's conservation check the local gate said AUTO_MERGE (8/8
killed) while the probe found all 11 rotations survive -- rediscovering the hand-built
"rotated orbit" limit automatically. It only finds invariances in the library you give
it: a cancellation kernel (e.g. sum-of-residuals = 0) is invisible to both tools.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable, List, Sequence, Tuple

from .core import Verifier

__all__ = ["InvarianceReport", "probe_invariance"]


@dataclass
class InvarianceReport:
    blind_to: List[str]          # transformations the verifier still accepts
    sees: List[str]              # transformations it rejects
    skipped: List[str]           # transformations that returned the same candidate
    errored: List[str]           # "name: ExceptionType: message" -- a transform or check that raised

    @property
    def pins_up_to_library(self) -> bool:
        return not self.blind_to


def probe_invariance(candidate: Any, verifier: Verifier,
                     transforms: Sequence[Tuple[str, Callable[[Any], Any]]],
                     same: Callable[[Any, Any], bool] = None) -> InvarianceReport:
    """Apply each named transformation to an accepted candidate and re-verify.

    Args:
        candidate: a candidate the verifier accepts (a red baseline raises ``ValueError``).
        verifier: the oracle to probe.
        transforms: ``[(name, fn)]`` with ``fn(candidate) -> transformed``.
        same: equality on candidates; a transform that returns an equal candidate is
            skipped (it says nothing about the verifier). Defaults to ``==`` with a
            numpy-aware fallback.
    """
    if not verifier.check(candidate).ok:
        raise ValueError("red baseline: the verifier rejects the candidate itself")
    if same is None:
        def same(a, b):
            try:
                import numpy as np
                return bool(np.array_equal(np.asarray(a), np.asarray(b)))
            except Exception:
                return a == b
    blind, sees, skipped, errored = [], [], [], []
    for name, fn in transforms:
        try:
            t = fn(candidate)
            if same(t, candidate):
                skipped.append(name); continue
            (blind if verifier.check(t).ok else sees).append(name)
        except Exception as e:  # reported, never silently dropped
            errored.append(f"{name}: {type(e).__name__}: {e}")
    return InvarianceReport(blind, sees, skipped, errored)
