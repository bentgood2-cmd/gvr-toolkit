"""Noun hypernym closure from Open English WordNet 2023 (jon-tow/open-english-wordnet-synset-2023, CC BY 4.0; sha256 in
MANIFEST). is_kind_of(word, category): some noun sense of `word` has some noun sense of `category` among its hypernyms
(hypernym and instance_hypernym links, transitive)."""
import json, functools

PATH = '/home/claude/a19/oewn/open_english_wordnet_2023.jsonl'
IRREG = {'people': 'person', 'children': 'child', 'men': 'man', 'women': 'woman', 'feet': 'foot', 'teeth': 'tooth',
         'mice': 'mouse', 'geese': 'goose', 'fishes': 'fish', 'oxen': 'ox'}


def _load():
    lem, up = {}, {}
    for line in open(PATH):
        r = json.loads(line)
        if r['@partOfSpeech'] != 'n': continue
        sid = r['@id']
        for m in r['@members'].split():
            w = m[len('oewn-'):].rsplit('-', 1)[0].replace('_', ' ').lower()
            lem.setdefault(w, []).append(sid)
        up[sid] = [x['@target'] for x in (r.get('SynsetRelation') or []) if x['@relType'] in ('hypernym', 'instance_hypernym')]
    return lem, up


LEM, UP = _load()


def norm(w):
    w = w.lower(); return IRREG.get(w, w)


@functools.lru_cache(maxsize=None)
def ancestors(word):
    out, stack = set(), list(LEM.get(norm(word), []))
    while stack:
        s = stack.pop()
        for t in UP.get(s, []):
            if t not in out: out.add(t); stack.append(t)
    return frozenset(out)


def is_kind_of(word, category):
    return bool(set(LEM.get(norm(category), [])) & ancestors(word))
