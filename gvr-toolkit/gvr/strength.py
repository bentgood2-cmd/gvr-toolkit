"""Sampled verifier strength with an exact confidence interval.

``gate`` enumerates every mutant it is given. When the mutant population is too large to
enumerate -- higher-order mutants grow as C(m, k) -- strength has to be *estimated*. This
module samples the population and reports the kill rate with an exact Clopper-Pearson
interval, so a run that kills every sampled mutant says "strength >= lo", not "100 %".

Evidence (``experiments/vpvnp``, C1/C2): across 12 functions, first-order results did not
predict second-order survival (pooled survivor recall 0.55, 95 % CI 0.35-0.73; P0
under-counted survivors, i.e. made the verifier look *stronger*). Most of the missed
survivors were equivalent rewrites (7 of 10), so this is a measurement aid, not a new
gate decision. The interval was calibrated: pooled coverage 0.987 at nominal 0.95.
"""
from __future__ import annotations
import itertools, random
from dataclasses import dataclass, field
from typing import Any, Callable, List, Sequence, Tuple, Union

from .core import Verifier

__all__ = ["StrengthEstimate", "estimate_strength", "clopper_pearson", "sample_combinations"]


def clopper_pearson(x: int, n: int, alpha: float = 0.05) -> Tuple[float, float]:
    """Exact two-sided binomial interval for x successes in n trials."""
    from scipy.stats import beta
    lo = 0.0 if x == 0 else float(beta.ppf(alpha / 2, x, n - x + 1))
    hi = 1.0 if x == n else float(beta.ppf(1 - alpha / 2, x + 1, n - x))
    return lo, hi


@dataclass
class StrengthEstimate:
    killed: int
    sampled: int
    rate: float                   # killed / sampled
    ci: Tuple[float, float]       # exact interval for the population kill rate
    survivors: List[Tuple[str, Any]] = field(default_factory=list)

    def __str__(self) -> str:
        return (f"strength {self.rate:.3f} ({self.killed}/{self.sampled}), "
                f"{100 * (1 - 0.05):.0f}% CI [{self.ci[0]:.3f}, {self.ci[1]:.3f}]")


def estimate_strength(candidate: Any, verifier: Verifier,
                      population: Union[Sequence[Tuple[str, Any]], Callable[[random.Random], Tuple[str, Any]]],
                      n: int = 200, seed: int = 0, alpha: float = 0.05) -> StrengthEstimate:
    """Estimate the fraction of a mutant population the verifier kills.

    Args:
        candidate: an accepted candidate (a red baseline raises ``ValueError``).
        verifier: the oracle being measured.
        population: either a sequence of ``(label, mutant)`` (sampled uniformly with
            replacement) or ``draw(rng) -> (label, mutant)``.
        n: number of draws.
        seed: RNG seed (results are reproducible).
        alpha: 1 - confidence level.
    """
    if not verifier.check(candidate).ok:
        raise ValueError("red baseline: the verifier rejects the candidate itself")
    rng = random.Random(seed)
    draw = population if callable(population) else (lambda r: population[r.randrange(len(population))])
    killed, survivors = 0, []
    for _ in range(n):
        label, mut = draw(rng)
        try:
            ok = verifier.check(mut).ok
        except Exception:
            ok = False  # a mutant the verifier cannot even run is rejected
        if ok:
            survivors.append((label, mut))
        else:
            killed += 1
    return StrengthEstimate(killed, n, killed / n, clopper_pearson(killed, n, alpha), survivors)


def sample_combinations(items: Sequence[Any], k: int,
                        compatible: Callable[[Tuple[Any, ...]], bool] = lambda c: True
                        ) -> Callable[[random.Random], Tuple[str, Tuple[Any, ...]]]:
    """A ``draw`` for k-th-order mutants: a uniform random k-subset of first-order
    mutation sites that satisfies ``compatible`` (e.g. distinct AST nodes). Rejection
    sampling keeps it uniform over compatible subsets."""
    idx = range(len(items))
    def draw(rng: random.Random):
        for _ in range(10_000):
            c = tuple(sorted(rng.sample(idx, k)))
            combo = tuple(items[j] for j in c)
            if compatible(combo):
                return ("+".join(map(str, c)), combo)
        raise RuntimeError("no compatible combination found in 10 000 draws")
    return draw
