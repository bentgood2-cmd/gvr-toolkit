"""Gold-free unit check, v3: units from a dependency parse (spaCy en_core_web_sm) instead of word position.
Unit of a number occurrence = (lemma of the noun the number modifies, lemma of the noun after an attached 'of'), found by the
dependency parse: the number token must be a nummod (or quantmod/compound) of a NOUN/PROPN head. Numbers in the question sentence,
and numbers not attached to a noun ('9 died'), have no unit. The mismatch rule is v2's (units_pos.mismatch = units.mismatch logic):
+ or - across different units, unless the question sentence names both heads, or the heads agree and the question names exactly
one of the two of-words."""
import sys
sys.path.insert(0, '/home/claude/a17'); sys.path.insert(1, '/home/claude/codi_real')
import spacy, relevance as RV, audit9 as G
import units as U2                       # v2: question_span, differ() and mismatch() are reused unchanged

NLP = spacy.load('en_core_web_sm', disable=['ner'])
_cache = {}


def parse(q):
    if q not in _cache: _cache[q] = NLP(q)
    return _cache[q]


def token_at(doc, start):
    for t in doc:
        if t.idx <= start < t.idx + len(t.text): return t
    return None


def unit_of(doc, m):
    t = token_at(doc, m.start())
    if t is None or t.dep_ not in ('nummod', 'quantmod', 'compound') or t.head.pos_ not in ('NOUN', 'PROPN'): return None
    h = t.head; of = None
    for c in h.children:
        if c.dep_ == 'prep' and c.lower_ == 'of':
            for g in c.children:
                if g.dep_ == 'pobj' and g.pos_ in ('NOUN', 'PROPN'): of = g.lemma_.lower()
    return (h.lemma_.lower(), of)


def units(q):
    doc = parse(q); qs, _ = RV.question_span(q)
    return [None if m.start() >= qs else unit_of(doc, m) for m, v in G.qnumbers(q)]


def qwords(q):
    doc = parse(q); qs, qe = RV.question_span(q)
    return {t.lemma_.lower() for t in doc if qs <= t.idx < qe}


mismatch = U2.mismatch
