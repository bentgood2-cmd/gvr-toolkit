"""Coverage gate (mutation testing) and survivor triage -- domain-general.

After a candidate passes a verifier, a different question remains: does the verifier
actually *pin* the behavior, or would it accept nearby wrong answers too? Mutation
testing answers it. Perturb the accepted candidate; any mutant the verifier still
accepts is behavior the verifier does not constrain.

    gate(candidate, verifier, mutate) -> GateResult   # AUTO_MERGE / ESCALATE / INCONCLUSIVE
    triage(candidate, survivors, distinguish)         # equivalent mutant vs real gap

The mutation score is a quantitative measure of VERIFIER STRENGTH: the same fix scores
high under a strong oracle and low under a weak one. A surviving mutant is not
automatically a coverage gap -- it may be an *equivalent mutant* (behaviorally
identical, hence unkillable); separating the two is undecidable in general, so the gate
is a review aid, never a silent auto-accept.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable, Iterable, List, Tuple

from .core import Verifier

__all__ = ["GateResult", "gate", "triage"]

AUTO_MERGE, ESCALATE, INCONCLUSIVE = "AUTO_MERGE", "ESCALATE", "INCONCLUSIVE"


@dataclass
class GateResult:
    decision: str                 # AUTO_MERGE | ESCALATE | INCONCLUSIVE
    killed: int
    total: int
    survivors: List[Tuple[str, Any]]


def gate(candidate: Any, verifier: Verifier,
         mutate: Callable[[Any], Iterable[Tuple[str, Any]]]) -> GateResult:
    """Mutation-test an accepted candidate against its own verifier.

    Args:
        candidate: a candidate the verifier already accepts (red baseline is rejected).
        verifier: the oracle to probe.
        mutate: ``mutate(candidate) -> iterable of (label, mutant)``.

    Returns:
        GateResult. ESCALATE if any mutant survives (behavior the oracle doesn't pin);
        AUTO_MERGE if all mutants are killed; INCONCLUSIVE if no mutants were produced.
    """
    if not verifier.check(candidate).ok:
        return GateResult(INCONCLUSIVE, 0, 0, [])  # red baseline: not a candidate to gate
    killed, survivors = 0, []
    for label, mut in mutate(candidate):
        try:
            ok = verifier.check(mut).ok
        except Exception:
            continue  # a mutant that cannot even be checked is not a real kill
        if ok:
            survivors.append((label, mut))
        else:
            killed += 1
    total = killed + len(survivors)
    if total == 0:
        return GateResult(INCONCLUSIVE, 0, 0, [])
    return GateResult(ESCALATE if survivors else AUTO_MERGE, killed, total, survivors)


def triage(candidate: Any, survivors: List[Tuple[str, Any]],
           distinguish: Callable[[Any, Any], bool]) -> dict:
    """Classify each surviving mutant as an equivalent mutant or a true coverage gap.

    Args:
        candidate: the accepted candidate.
        survivors: ``(label, mutant)`` pairs from :func:`gate`.
        distinguish: ``distinguish(candidate, mutant) -> True`` if some probe makes
            them differ (a true gap) or ``False`` if identical over the probe set
            (equivalent). This is testing-strength evidence, not a proof.

    Returns:
        ``{"equivalent": [labels], "gaps": [labels]}``.
    """
    out = {"equivalent": [], "gaps": []}
    for label, mut in survivors:
        out["gaps" if distinguish(candidate, mut) else "equivalent"].append(label)
    return out
