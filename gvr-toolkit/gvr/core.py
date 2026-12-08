"""Core of the Generate -> Verify -> Repair framework.

This module is the reusable distillation of the whole project: a small, documented
vocabulary for proposing candidate solutions and checking them against oracles of
decreasing strength, plus the repair loop that ties them together.

The central thesis the API encodes:

    The generator decides which answers are *reachable*; the verifier decides which
    are *trustworthy*. A weak verifier does not merely miss errors -- it manufactures
    false confidence. So verification is first-class and tiered by strength:

        ReferenceVerifier   -- differential against a trusted reference (strongest;
                               pins the answer where a reference exists).
        MetamorphicVerifier -- relations the answer MUST satisfy, needing no reference
                               (necessary, not sufficient).
        ConsensusVerifier   -- several independent verifiers; detects disagreement,
                               not truth.

Trust always bottoms out on one of three things: a reference, an axiom, or a human.
See ``docs/ARCHITECTURE.md`` and ``docs/FINDINGS.md``.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, List, Optional, Sequence, Tuple

__all__ = [
    "Verdict", "Verifier", "ReferenceVerifier", "MetamorphicVerifier",
    "ConsensusVerifier", "Generator", "RepairResult", "repair",
]


@dataclass
class Verdict:
    """The result of a single verification.

    Attributes:
        ok: whether the candidate passed.
        detail: human-readable explanation.
        counterexample: a concrete witness of failure, fed back to the generator.
    """
    ok: bool
    detail: str = ""
    counterexample: Any = None


# --------------------------------------------------------------------------- #
# Verifier tiers
# --------------------------------------------------------------------------- #
class Verifier:
    """Abstract oracle. Subclasses implement :meth:`check`."""
    tier: str = "abstract"

    def check(self, candidate: Any) -> Verdict:  # pragma: no cover - interface
        raise NotImplementedError


class ReferenceVerifier(Verifier):
    """Differential oracle: the candidate must match a trusted reference on sampled inputs.

    This is the strongest tier and the only one that can *pin* an answer. It exists
    only where an independent, trusted reference is available.

    Args:
        reference: ``reference(inp) -> expected_output``.
        run: ``run(candidate, inp) -> actual_output``.
        sample_inputs: ``sample_inputs(n) -> iterable of inputs`` (smallest-first is
            best, so the returned counterexample is minimal).
        equal: equality predicate on outputs (defaults to ``==``).
        n: number of inputs to sample per check.
    """
    tier = "reference"

    def __init__(self, reference: Callable, run: Callable,
                 sample_inputs: Callable[[int], Iterable],
                 equal: Optional[Callable[[Any, Any], bool]] = None, n: int = 200):
        self.reference, self.run = reference, run
        self.sample_inputs, self.n = sample_inputs, n
        self.equal = equal or (lambda a, b: a == b)

    def check(self, candidate: Any) -> Verdict:
        for inp in self.sample_inputs(self.n):
            try:
                a, b = self.run(candidate, inp), self.reference(inp)
            except Exception as e:  # a crash is a failed verification
                return Verdict(False, f"error on {inp!r}: {type(e).__name__}: {e}", inp)
            if not self.equal(a, b):
                return Verdict(False, f"differs on {inp!r}: {a!r} != {b!r}", inp)
        return Verdict(True, f"matched reference on {self.n} inputs")


class MetamorphicVerifier(Verifier):
    """Checks relations the correct answer must satisfy -- no reference required.

    NECESSARY, NOT SUFFICIENT: passing every relation does not prove correctness
    (several incompatible candidates can pass). It can only *reject* the incoherent.

    Args:
        relations: list of ``(name, predicate)`` where ``predicate(candidate) -> bool``.
    """
    tier = "metamorphic"

    def __init__(self, relations: Sequence[Tuple[str, Callable[[Any], bool]]]):
        self.relations = list(relations)

    def check(self, candidate: Any) -> Verdict:
        for name, rel in self.relations:
            try:
                ok = bool(rel(candidate))
            except Exception as e:
                return Verdict(False, f"relation {name!r} errored: {e}")
            if not ok:
                return Verdict(False, f"violates {name!r}")
        return Verdict(True, f"all {len(self.relations)} relations hold (necessary, not sufficient)")


class ConsensusVerifier(Verifier):
    """Several independent verifiers must agree.

    Detects DISAGREEMENT, not truth: if the true answer is outside the hypothesis
    space of every sub-verifier, they can all agree and all be wrong (see the
    epidemiology study). Use it to map robust agreement vs genuine conflict.

    Args:
        verifiers: the sub-verifiers to poll.
    """
    tier = "consensus"

    def __init__(self, verifiers: Sequence[Verifier]):
        self.verifiers = list(verifiers)

    def check(self, candidate: Any) -> Verdict:
        results = [(v.tier, v.check(candidate)) for v in self.verifiers]
        oks = [r.ok for _, r in results]
        if all(oks):
            return Verdict(True, "unanimous pass (robust; not a proof of truth)")
        if not any(oks):
            return Verdict(False, "unanimous reject")
        passed = [t for (t, r) in results if r.ok]
        failed = [t for (t, r) in results if not r.ok]
        return Verdict(False, f"DISAGREEMENT: passed={passed} failed={failed} "
                              f"(genuine conflict or misspecification)")


# --------------------------------------------------------------------------- #
# Generator slot
# --------------------------------------------------------------------------- #
class Generator:
    """Abstract generator. Subclasses yield candidate solutions.

    The generator sets the ceiling: the loop can only reach fixes the generator can
    express. ``propose`` receives the first counterexample so it can steer; a generator
    may also define ``observe(candidate, verdict)``, which ``repair`` calls after every
    check, to see each later counterexample.
    """
    label: str = "abstract"

    def propose(self, buggy: Any, counterexample: Any) -> Iterable[Any]:  # pragma: no cover
        raise NotImplementedError


# --------------------------------------------------------------------------- #
# The loop
# --------------------------------------------------------------------------- #
@dataclass
class RepairResult:
    fixed: bool
    candidate: Any = None
    tries: int = 0
    detail: str = ""
    history: List[str] = field(default_factory=list)


def repair(buggy: Any, generator: Generator, verifier: Verifier,
           budget: int = 500) -> RepairResult:
    """Run generate -> verify -> repair until the verifier passes or the budget runs out.

    Args:
        buggy: the starting (failing) candidate.
        generator: proposes candidates given the latest counterexample.
        verifier: the oracle; its counterexamples steer the generator.
        budget: maximum candidates to try.

    Returns:
        RepairResult with the accepted candidate (if any) and a short history.
    """
    v = verifier.check(buggy)
    if v.ok:
        return RepairResult(True, buggy, 0, "already passes", [v.detail])
    hist, ce, tries = [f"baseline fails: {v.detail}"], v.counterexample, 0
    for cand in generator.propose(buggy, ce):
        tries += 1
        vv = verifier.check(cand)
        observe = getattr(generator, "observe", None)
        if observe is not None:          # optional feedback hook: lets a generator see each verdict
            observe(cand, vv)
        if vv.ok:
            hist.append(f"candidate {tries} accepted: {vv.detail}")
            return RepairResult(True, cand, tries, vv.detail, hist)
        ce = vv.counterexample
        if tries >= budget:
            break
    hist.append(f"budget exhausted after {tries} candidates")
    return RepairResult(False, None, tries, "budget exhausted", hist)
