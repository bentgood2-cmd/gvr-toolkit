"""Unit check v4 = v3 (dependency-parser units, A18) + a category exception from WordNet: a + or - node joining two different
heads is NOT a mismatch if some noun in the question sentence is a WordNet hypernym of both (e.g. goldfish + catfish asked about
fishes; girls + boys asked about people). The same exception is applied to two different of-words under the same head."""
import sys
sys.path.insert(0, '/home/claude/a19'); sys.path.insert(0, '/home/claude/a18'); sys.path.insert(1, '/home/claude/a17'); sys.path.insert(2, '/home/claude/codi_real')
import relevance as RV, units_pos as UP, lexicon as L

units = UP.units
qwords = UP.qwords


def qnouns(q):
    doc = UP.parse(q); qs, qe = RV.question_span(q)
    return {t.lemma_.lower() for t in doc if qs <= t.idx < qe and t.pos_ in ('NOUN', 'PROPN')} | \
           {t.lower_ for t in doc if qs <= t.idx < qe and t.pos_ in ('NOUN', 'PROPN')}


def same_category(a, b, N):
    return any(L.is_kind_of(a, c) and L.is_kind_of(b, c) for c in N)


def differ(ua, ub, Q, N):
    (ha, oa), (hb, ob) = ua, ub
    if ha != hb: return not (ha in Q and hb in Q) and not same_category(ha, hb, N)
    if oa and ob and oa != ob: return (oa in Q or ob in Q) and not (oa in Q and ob in Q) and not same_category(oa, ob, N)
    return False


def mismatch(E, U, Q, N):
    if E[0] == 'q': return U[E[2]], False
    if E[0] == 'c': return None, False
    ua, ma = mismatch(E[2], U, Q, N); ub, mb = mismatch(E[3], U, Q, N)
    if ma or mb: return None, True
    if E[1] in '+-':
        if ua is not None and ub is not None and differ(ua, ub, Q, N): return None, True
        return (ua if ua is not None else ub), False
    return None, False
