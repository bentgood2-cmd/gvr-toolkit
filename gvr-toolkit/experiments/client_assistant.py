#!/usr/bin/env python3
"""Client-facing code-explaining assistant for the repair retainer.

Wired to the repo and the agent's diffs. Answers client questions grounded in the actual patches and
test results, keeping the human accountable:
  mode='approve'   -> drafts in the operator's voice for the operator to send.
  mode='disclosed' -> replies as a labelled assistant, never posing as the human.

Discipline from the rest of the project: answers only what it can ground; factual questions answered
DETERMINISTICALLY from the diff/tests (no model, no fabrication); open-ended ones use the pluggable
LLM backend grounded in the specific patch; judgment/scope/pricing/timeline questions are ESCALATED.
"""
import os, re, json, difflib, urllib.request, urllib.error

def nospace(s): return re.sub(r'\s', '', s)

class Record:
    def __init__(self, name, buggy, patched, tests_total):
        self.name = name; self.tests_total = tests_total
        bl = [l for l in buggy.splitlines() if l.strip()]
        pl = [l for l in patched.splitlines() if l.strip()]
        sm = difflib.SequenceMatcher(a=[nospace(l) for l in bl], b=[nospace(l) for l in pl])
        self.n_changed = 0; self.first = None; lines = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal': continue
            self.n_changed += max(i2 - i1, j2 - j1)
            for l in bl[i1:i2]: lines.append('- ' + l.strip())
            for l in pl[j1:j2]: lines.append('+ ' + l.strip())
            if self.first is None:
                self.first = ((bl[i1:i2] or ['(nothing)'])[0].strip(), (pl[j1:j2] or ['(nothing)'])[0].strip())
        self.diff = '\n'.join(lines)
    def summary(self):
        if self.n_changed <= 1 and self.first:
            return f'a one-line fix: `{self.first[0]}` became `{self.first[1]}`'
        return f'a {self.n_changed}-line change in the logic (full before/after available)'

def build_kb():
    from quixbugs import load
    from me_as_model import FIX
    from repair_agent import run_tests
    recs = {}
    for name, buggy, tests in load():
        if name in FIX and run_tests(FIX[name], name, tests)[0]:
            recs[name] = Record(name, buggy, FIX[name], len(tests))
    return recs

# ---------------- routing (word-boundary aware) ----------------
ESC = [r'\bprices?\b|\bcosts?\b|how much|invoice|\bpays?\b|\bpaid\b|payment|\brates?\b|refund|discount|budget|quote',
       r'\bwhen\b|deadline|\beta\b|how long|guarantee|\bpromise\b|\bcommit\b|by (monday|tuesday|wednesday|thursday|friday|next week|eod|tomorrow)',
       r'can you also|\badd (a|an|the|more|new|another)\b|new feature|\bimplement\b|redesign|\bbuild (a|an|the|me)\b|instead',
       r'\bhire\b|contract|\bnda\b|\blegal\b|\bsign\b|get on a call|schedule a (call|meeting)|terminate|cancel']
FACT = [r'what (did you |was |)chang|show (me )?(the )?(diff|change)|\bdiff\b',
        r'\btests?\b|\bpass(ed|es)?\b|did it (work|pass)',
        r'what (was|is) (the )?bug|what was wrong|which file|what file|what broke']
def route(q):
    ql = q.lower()
    if any(re.search(p, ql) for p in ESC): return 'escalate'
    if any(re.search(p, ql) for p in FACT): return 'factual'
    return 'explain'
def target(q, kb):
    ql = q.lower()
    hits = []
    for name in kb:
        forms = {name.lower(), name.replace('_', ' ').lower()}
        if any(re.search(r'\b' + re.escape(f) + r'\b', ql) for f in forms):
            hits.append(name)
    return max(hits, key=len) if hits else None   # longest = most specific identifier match

# ---------------- pluggable LLM backend (same slot as the repair agent) ----------------
def llm_available(): return bool(os.environ.get('LLM_API_KEY'))
def build_llm_request(system, user):
    base = os.environ.get('LLM_API_BASE', 'https://api.openai.com/v1').rstrip('/')
    body = {'model': os.environ.get('LLM_MODEL', 'gpt-4o-mini'), 'temperature': 0.3,
            'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}
    return base + '/chat/completions', {'Authorization': 'Bearer ***', 'Content-Type': 'application/json'}, body
def llm_call(system, user):
    url, headers, body = build_llm_request(system, user)
    headers['Authorization'] = f"Bearer {os.environ.get('LLM_API_KEY','')}"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())['choices'][0]['message']['content'].strip()

class ClientAssistant:
    def __init__(self, kb, operator='Alex', mode='approve', signoff='Best,\nAlex'):
        self.kb = kb; self.op = operator; self.mode = mode; self.signoff = signoff
    def _frame(self, body, sources):
        src = ('\n\nGrounded in: ' + ', '.join(sources)) if sources else ''
        if self.mode == 'disclosed': return f'[{self.op}’s assistant]\n{body}{src}'
        return f'[DRAFT for {self.op} to review & send]\n{body}{src}\n\n{self.signoff}'
    def grounding_for(self, name):
        r = self.kb[name]
        return (f'Function: {name}\nWhat changed: {r.summary()}\nTests: passes all {r.tests_total}\n\nDiff:\n{r.diff}')
    def ask(self, q):
        r = route(q)
        if r == 'escalate':
            return dict(route='escalate', to_client=None,
                        to_operator=f'For you (not a code fact): "{q}"')
        name = target(q, self.kb)
        if name is None:
            return dict(route=r, to_client=self._frame(
                f'I don’t have that specific change on file — {self.op} will confirm.', []),
                to_operator=f'No patch record matches: "{q}"')
        rec = self.kb[name]; ql = q.lower()
        if r == 'factual':
            if 'diff' in ql or 'show' in ql:
                body = f'Here’s exactly what changed in `{name}`:\n```diff\n{rec.diff}\n```'
            elif re.search(r'\btests?\b|\bpass', ql):
                body = f'Yes — `{name}` now passes all {rec.tests_total} of its test cases, which is how the fix was confirmed.'
            elif 'bug' in ql or 'wrong' in ql or 'broke' in ql:
                body = f'The bug in `{name}` was {rec.summary()}. The rest of the function was already correct.'
            else:
                body = f'In `{name}`: {rec.summary()}; it now passes all {rec.tests_total} tests.'
            return dict(route='factual', to_client=self._frame(body, [f'{name} patch', f'{name} tests']), to_operator=None)
        # explain -> LLM, grounded in this record
        system = (f"You are {self.op}'s code assistant talking to a non-expert client. Explain clearly and "
                  f"honestly using ONLY the patch and test facts given. If the answer isn't in them, say "
                  f"you'll check with {self.op}. Never state timelines, scope, or price.")
        user = f'Client question: {q}\n\n{self.grounding_for(name)}'
        if llm_available():
            return dict(route='explain', to_client=self._frame(llm_call(system, user), [f'{name} patch', f'{name} tests']), to_operator=None)
        return dict(route='explain', to_client=None, name=name, system=system, grounding=self.grounding_for(name),
                    to_operator=f'Explain-type Q on `{name}`; needs the model backend. Grounded prompt prepared.')

if __name__ == '__main__':
    kb = build_kb(); A = ClientAssistant(kb, operator='Alex', mode='disclosed')
    print(f'knowledge base: {len(kb)} fixes on file\n')
    demo = ["What changed in the quicksort fix?", "Did the gcd fix pass the tests?",
            "What was the bug in bitcount?", "Why is the new quicksort correct for duplicates?",
            "How much will the next ten fixes cost and can you finish by Friday?",
            "Can you also add a login feature?", "What did you change in the payroll module?"]
    for q in demo:
        res = A.ask(q); print('CLIENT:', q)
        if res['route'] == 'escalate': print('  -> ESCALATED:', res['to_operator'])
        elif res.get('to_client'): print('  -> ' + res['to_client'].replace('\n', '\n     '))
        else: print('  -> explain-path (needs model); grounded prompt ready for', res['name'])
        print()
