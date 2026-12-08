"""Impossibility certificates: prove that NO candidate a generator can produce will pass.

When ``repair`` exhausts its budget it learns nothing: the fix may be just out of reach,
or may not exist in the generator's family at all. For generators that are *affine* in
their parameters -- candidate(a) evaluated on the verifier's sample inputs equals
``offset + B @ a`` -- exact rational linear algebra can decide the second case:

* target - offset outside the column span of B  ->  IMPOSSIBLE (no real/rational ``a``)
* B has full column rank -> the unique solution is exact; if it is fractional or outside
  the generator's integer box -> IMPOSSIBLE
* otherwise -> UNDETERMINED (never "possible": the certificate is one-sided)

Evidence (``experiments/vpvnp``, C4): 600 instances checked against brute force -- 0 false
certificates (200 possible instances); 300/400 impossible instances certified. Every
miss was the one documented blind spot: rank-deficient B with the target in span
(0/100 certified). Median 0.10 ms per certificate vs 0.57 ms (k=3) and 27 ms (k=5) for
``repair`` to exhaust the same generator; the gap grows as (2*box+1)**k.

Applies only where the generator is affine in its parameters and the verifier is exact
equality on finitely many inputs (as ``ReferenceVerifier`` is).
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
from typing import List, Optional, Sequence

__all__ = ["Certificate", "certify_affine", "exact_solve"]

IMPOSSIBLE, UNDETERMINED = "IMPOSSIBLE", "UNDETERMINED"


@dataclass
class Certificate:
    status: str                       # IMPOSSIBLE | UNDETERMINED
    reason: str
    rank: int
    solution: Optional[List[Fraction]] = None


def exact_solve(A: Sequence[Sequence], b: Sequence):
    """Solve A a = b over the rationals. Returns (consistent, rank, unique_solution|None)."""
    m, k = len(A), len(A[0])
    M = [[Fraction(x) for x in row] + [Fraction(bi)] for row, bi in zip(A, b)]
    piv, r = [], 0
    for c in range(k + 1):
        p = next((i for i in range(r, m) if M[i][c] != 0), None)
        if p is None:
            continue
        if c == k:
            return False, r, None
        M[r], M[p] = M[p], M[r]
        M[r] = [x / M[r][c] for x in M[r]]
        for i in range(m):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * bb for a, bb in zip(M[i], M[r])]
        piv.append(c)
        r += 1
        if r == m:
            break
    if any(all(M[i][j] == 0 for j in range(k)) and M[i][k] != 0 for i in range(r, m)):
        return False, r, None
    if r < k:
        return True, r, None
    sol = [Fraction(0)] * k
    for i, c in enumerate(piv):
        sol[c] = M[i][k]
    return True, r, sol


def certify_affine(basis: Sequence[Sequence], offset: Sequence, target: Sequence,
                   box: Optional[int] = None, integer: bool = True) -> Certificate:
    """Try to certify that no parameter vector of an affine generator reaches the target.

    Args:
        basis: m x k values, ``basis[i][j]`` = j-th basis function at sample input i.
        offset: length-m values of the parameter-free part at each sample input.
        target: length-m reference outputs at the same inputs.
        box: if given, parameters are restricted to integers in [-box, box].
        integer: parameters must be integers (ignored when False and box is None).
    """
    ok, rank, sol = exact_solve(basis, [Fraction(t) - Fraction(o) for t, o in zip(target, offset)])
    if not ok:
        return Certificate(IMPOSSIBLE, "target is outside the span of the generator's basis", rank)
    if sol is not None:
        if integer and any(s.denominator != 1 for s in sol):
            return Certificate(IMPOSSIBLE, "the only solution needs non-integer parameters", rank, sol)
        if box is not None and any(abs(s) > box for s in sol):
            return Certificate(IMPOSSIBLE, f"the only solution lies outside the box [-{box}, {box}]", rank, sol)
        return Certificate(UNDETERMINED, "a unique in-family solution exists (not a certificate of possibility "
                                         "beyond the sampled inputs)", rank, sol)
    return Certificate(UNDETERMINED, "basis is rank-deficient and the target is in span; "
                                     "integer/box feasibility not decided", rank)
