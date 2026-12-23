"""Gold-free unit check of a gloss (reads only the question text and the gloss).
Unit of a number occurrence = its head noun (first content word after it, singularised) plus the word after 'of' if one follows
(e.g. '6 cups of sugar' -> ('cup', 'sugar'); '19 red peaches' -> ('peach', None)); numbers in the question sentence and numbers without a head noun have no unit.
For + and -, two operands with known units must have the same unit; a node's unit is its operands' common unit for + and -, and
unknown for * and / (rates and products change units). A gloss has a UNIT MISMATCH if any + or - node joins two different known units."""
import re, sys
sys.path.insert(0, '/home/claude/a17'); sys.path.insert(1, '/home/claude/codi_real')
import relevance as RV, audit9 as G


def unit_of(q, m):
    """(head, of-word or None): head = last word of the run of content words right after the number ('19 red peaches' -> peach)."""
    after = re.split(r'[.,;:?!]', q[m.end():], maxsplit=1)[0]
    ws = RV.words(after)[:8]
    run, j = [], 0
    while j < len(ws) and ws[j] not in RV.STOP and len(run) < 3: run.append(ws[j]); j += 1
    if not run: return None
    head = RV.sing(run[-1]); of = None
    if j + 1 < len(ws) and ws[j] == 'of' and ws[j + 1] not in RV.STOP: of = RV.sing(ws[j + 1])
    return (head, of)


def units(q):
    qs, _ = RV.question_span(q)
    return [None if m.start() >= qs else unit_of(q, m) for m, v in G.qnumbers(q)]


def qwords(q):
    qs, qe = RV.question_span(q)
    return {RV.sing(w) for w in RV.words(q[qs:qe])}


def differ(ua, ub, Q):
    """Different units, unless the question names both heads (a comparison) or the heads agree and the question names neither
    of-word (e.g. packs of cookies + packs of cake, asked about packs)."""
    (ha, oa), (hb, ob) = ua, ub
    if ha != hb: return not (ha in Q and hb in Q)
    if oa and ob and oa != ob: return (oa in Q or ob in Q) and not (oa in Q and ob in Q)
    return False


def mismatch(E, U, Q=frozenset()):
    """(unit or None, mismatch: bool) for an audit11 gloss tree E with occurrence leaves ('q', v, k); Q = question-sentence words."""
    if E[0] == 'q': return U[E[2]], False
    if E[0] == 'c': return None, False
    ua, ma = mismatch(E[2], U, Q); ub, mb = mismatch(E[3], U, Q)
    if ma or mb: return None, True
    if E[1] in '+-':
        if ua is not None and ub is not None and differ(ua, ub, Q): return None, True
        return (ua if ua is not None else ub), False
    return None, False
