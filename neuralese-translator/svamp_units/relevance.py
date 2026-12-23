"""Gold-free relevance of each number in a word problem (no reference solution, no model).
Rule: a number occurrence is FLAGGED (likely distractor) if it is not in the question sentence and the first content word after it
(its head noun, singularised) does not occur in the question sentence. Question sentence = the last sentence of the text.
Numbers with no content word after them are not flagged (unknown)."""
import re, sys
sys.path.insert(0, '/home/claude/codi_real')
import audit9 as G

STOP = set('''a an the of and or to in on at for with by from per each every more than less fewer some his her their its my your our
this that these those is are was were be been has have had do does did will would can could he she they it we you i them him then
there here also just only all both total other another same new old very much many few about over under after before into out up
down off again still more most such so as if but while when where which who whom what how'''.split())


def words(s):
    return [w for w in re.findall(r"[a-z]+", s.lower())]


def sing(w):
    if len(w) > 4 and w.endswith('ies'): return w[:-3] + 'y'
    if len(w) > 3 and w.endswith('es') and (w[-3] in 'sxz' or w[-4:-2] in ('ch', 'sh')): return w[:-2]
    if len(w) > 3 and w.endswith('s') and not w.endswith('ss'): return w[:-1]
    return w


def question_span(q):
    parts = [m for m in re.finditer(r'[^.?!]+[.?!]?', q) if m.group().strip()]
    return parts[-1].start(), parts[-1].end()


def head_noun(q, end):
    after = q[end:]
    after = re.split(r'[.,;:?!]', after, maxsplit=1)[0]
    for w in words(after)[:4]:
        if w not in STOP: return sing(w)
    return None


def flags(q):
    """[(value, flagged: True/False/None)] for every numeric occurrence, in order."""
    qs, qe = question_span(q); qwords = {sing(w) for w in words(q[qs:qe])}
    out = []
    for m, v in G.qnumbers(q):
        if m.start() >= qs: out.append((v, False)); continue
        h = head_noun(q, m.end())
        out.append((v, None if h is None else (h not in qwords)))
    return out
