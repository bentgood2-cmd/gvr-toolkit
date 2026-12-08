"""Spec gate: gate the specification, not only the candidate.

``gate`` asks whether the verifier rejects nearby wrong candidates. It cannot say *which
part* of the specification is doing the work. ``ablate_relations`` runs each relation of a
metamorphic spec alone against a mutant pool and reports:

* ``kills``      -- mutants the relation rejects on its own
* ``unique``     -- mutants only this relation rejects
* ``unexercised``-- relations that reject nothing in the pool

An unexercised relation is a review flag with three possible causes: the relation is
vacuous, the input sampler never reaches the case it guards, or the mutation operators
never produce the fault it checks. It is evidence about (spec, sampler, pool), not proof
that the relation is wrong.

Evidence (``experiments/vpvnp``, C5, 3 functions): planted vacuous relations localized 3/3
(candidate gate detected 1/3); weak samplers flagged 3/3 (candidate gate 1/3); 0 false
alarms on correct specs. Neither tool detects a wrong-but-strong reference (a spec that
precisely encodes the wrong intent). Small corpus -- treat the rates as indicative.

Mutants that crash are charged to execution, not to any relation: pass relations that
run the candidate once per input and treat a crash as "not my fault" (see the C5 script),
or supply ``executes`` so crashing mutants are removed from the pool first.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

__all__ = ["AblationReport", "ablate_relations"]


@dataclass
class AblationReport:
    kills: Dict[str, Set[str]]
    unique: Dict[str, int]
    unexercised: List[str]
    errored: Dict[str, int]
    pool: int


def ablate_relations(relations: Sequence[Tuple[str, Callable[[Any], bool]]],
                     mutants: Sequence[Tuple[str, Any]],
                     executes: Optional[Callable[[Any], bool]] = None) -> AblationReport:
    """Measure what each relation of a spec contributes against a mutant pool.

    Args:
        relations: ``[(name, predicate)]`` as given to ``MetamorphicVerifier``.
        mutants: ``[(label, mutant)]`` pool (e.g. the same mutator ``gate`` uses).
        executes: optional ``executes(mutant) -> bool``; mutants for which it is False
            (crash, timeout) are excluded before attribution.
    """
    pool = [(l, m) for l, m in mutants if executes is None or executes(m)]
    kills: Dict[str, Set[str]] = {}
    errored: Dict[str, int] = {}
    for name, rel in relations:
        k, e = set(), 0
        for label, m in pool:
            try:
                if not rel(m):
                    k.add(label)
            except Exception:
                e += 1           # an erroring relation is not credited with a kill
        kills[name], errored[name] = k, e
    names = [n for n, _ in relations]
    unique = {n: len(kills[n] - set().union(*[kills[o] for o in names if o != n])) for n in names}
    return AblationReport(kills, unique, [n for n in names if not kills[n]], errored, len(pool))
