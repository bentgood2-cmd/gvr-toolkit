"""Cost-ordered verification cascades (added in 0.4.0; tested in experiments/fused_oracle).

A fused oracle runs several checks; a wrong candidate can stop at its first failing check,
while a correct one pays for all of them. Two findings from the fused-oracle studies shape
this module:

1. Detection depends on *sources of truth*, not on the number of checks. Checks that share
   a source (worked examples, in-regime tests and positive-domain algebra all come from the
   same idealised reference) miss the same errors (phi 0.72 to 1.00). A cascade therefore
   records each stage's source and warns when fewer than two distinct sources are present.
2. Checks are strongly dependent, so the classical ordering rule (sort by cost divided by
   rejection probability; Mitten 1960, Butterworth 1972), which is optimal only under
   independence, can be beaten by an order fitted to observed catches. Both are provided.
"""
from __future__ import annotations
import itertools, time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set

from .core import Verdict, Verifier

__all__ = ["Stage", "CascadeVerifier", "ratio_order", "empirical_order", "expected_cost"]


@dataclass
class Stage:
    """One check in a cascade.

    Attributes:
        verifier: the check.
        name: label used in verdicts and statistics.
        cost: expected cost per call (seconds, or any unit). ``None`` means measure it.
        source: where this check's truth comes from (e.g. "units", "reference", "data").
    """
    verifier: Verifier
    name: str
    cost: Optional[float] = None
    source: str = ""
    runs: int = field(default=0, init=False)
    rejects: int = field(default=0, init=False)
    seconds: float = field(default=0.0, init=False)

    @property
    def measured_cost(self) -> float:
        if self.cost is not None: return self.cost
        return self.seconds / self.runs if self.runs else 0.0

    @property
    def reject_rate(self) -> float:
        return self.rejects / self.runs if self.runs else 0.0


def ratio_order(costs: Sequence[float], reject_rates: Sequence[float]) -> List[int]:
    """Classical rule: increasing cost / rejection probability (optimal if checks are independent).
    A check that never rejects goes last, cheapest first among those."""
    key = lambda i: (costs[i] / reject_rates[i], 0) if reject_rates[i] > 0 else (float("inf"), costs[i])
    return sorted(range(len(costs)), key=key)


def expected_cost(order: Sequence[int], costs: Sequence[float], catches: Sequence[Set[int]]) -> float:
    """Mean cost per wrong candidate, stopping at its first rejecting stage.
    ``catches[k]`` is the set of stage indices that reject wrong candidate k."""
    tot = 0.0
    for caught in catches:
        for i in order:
            tot += costs[i]
            if i in caught: break
    return tot / len(catches) if catches else 0.0


def empirical_order(costs: Sequence[float], catches: Sequence[Set[int]], exhaustive_max: int = 8) -> List[int]:
    """Order fitted to observed catches, so dependence between checks is respected.
    Exhaustive search up to ``exhaustive_max`` stages; above that, a greedy rule on the
    still-uncaught candidates (cost / conditional catch rate). Ties keep the cheaper stage first."""
    n = len(costs)
    if n <= exhaustive_max:
        return list(min(itertools.permutations(range(n)), key=lambda o: (expected_cost(o, costs, catches), [costs[i] for i in o])))
    order, left, alive = [], set(range(n)), list(catches)
    while left:
        def score(i):
            hit = sum(1 for c in alive if i in c)
            return (costs[i] / hit, 0) if hit else (float("inf"), costs[i])
        i = min(left, key=score); order.append(i); left.discard(i)
        alive = [c for c in alive if i not in c]
    return order


class CascadeVerifier(Verifier):
    """Runs stages in order and stops at the first rejection (early exit).

    Every call updates each stage's run count, rejection count and measured time, so the
    cascade can re-order itself with :meth:`reorder` once it has seen enough candidates.

    Args:
        stages: the checks.
        min_sources: warn (in the verdict detail) if fewer distinct sources are present.
    """
    tier = "cascade"

    def __init__(self, stages: Sequence[Stage], min_sources: int = 2):
        self.stages = list(stages)
        self.min_sources = min_sources

    @property
    def sources(self) -> Set[str]:
        return {s.source or s.name for s in self.stages}

    def _source_note(self) -> str:
        k = len(self.sources)
        return "" if k >= self.min_sources else (
            f" [warning: {k} source(s) of truth; checks sharing a source miss the same errors]")

    def check(self, candidate: Any) -> Verdict:
        for s in self.stages:
            t = time.perf_counter()
            try:
                v = s.verifier.check(candidate)
            except Exception as e:  # a crashing check rejects, and says so
                v = Verdict(False, f"check errored: {type(e).__name__}: {e}")
            s.seconds += time.perf_counter() - t; s.runs += 1
            if not v.ok:
                s.rejects += 1
                return Verdict(False, f"rejected at stage {s.name!r} ({s.source or 'no source'}): {v.detail}"
                               + self._source_note(), v.counterexample)
        return Verdict(True, f"passed {len(self.stages)} stage(s) from {len(self.sources)} source(s)" + self._source_note())

    def reorder(self, catches: Optional[Sequence[Set[str]]] = None) -> List[str]:
        """Re-order the stages. With ``catches`` (per wrong candidate, the names of the stages that
        reject it, from a run of every stage), fit the order empirically; otherwise use the ratio
        rule on the reject rates observed in early-exit operation, which under-estimates the rates
        of later stages, so prefer ``catches`` when you have it. Returns the new order of names."""
        costs = [s.measured_cost for s in self.stages]
        if catches is not None:
            idx = {s.name: i for i, s in enumerate(self.stages)}
            order = empirical_order(costs, [{idx[n] for n in c if n in idx} for c in catches])
        else:
            order = ratio_order(costs, [s.reject_rate for s in self.stages])
        self.stages = [self.stages[i] for i in order]
        return [s.name for s in self.stages]
