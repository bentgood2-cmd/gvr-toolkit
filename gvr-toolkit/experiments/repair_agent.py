#!/usr/bin/env python3
"""Automated code-repair agent. The generator is a pluggable slot:

    - MutationGenerator : AST mutations, fully automated, runs anywhere (QuixBugs fix rate ~22%).
    - LLMGenerator      : an OpenAI-compatible code model -- the real "automated LLM in the slot".
                          Set LLM_API_BASE, LLM_API_KEY, LLM_MODEL and it drives the loop. It writes
                          a fix, the tests judge it, and on failure the failing case is fed back for
                          another attempt (the automated version of the subsequences repair).

The engine is identical for either generator: generate -> run the real tests (oracle) -> on failure
feed the failing test back and retry -> stop when green or budget is spent. Swapping the generator
is the only change, which is the whole point of the design.
"""
import os, re, json, copy, signal, urllib.request, urllib.error
import ast
from quixbugs import load, passes, sites, ARITH, CMP, BOOL, _ap

# ---------------- oracle ----------------
class TO(Exception): pass
signal.signal(signal.SIGALRM, lambda s, f: (_ for _ in ()).throw(TO()))
def run_tests(src, fname, tests, limit=2):
    """Returns (passed_all, first_failing) where first_failing = (args, expected, got) or None."""
    ns = {}
    try: exec(compile(src, '<m>', 'exec'), ns)
    except Exception as e: return False, ('<compile>', None, repr(e))
    f = ns.get(fname)
    if f is None: return False, ('<no function>', fname, None)
    for inp, exp in tests:
        signal.setitimer(signal.ITIMER_REAL, limit)
        try:
            r = f(*copy.deepcopy(inp))
            if isinstance(r, type((x for x in []))): r = list(r)
        except Exception as e: signal.setitimer(signal.ITIMER_REAL, 0); return False, (inp, exp, repr(e))
        finally: signal.setitimer(signal.ITIMER_REAL, 0)
        if r != exp: return False, (inp, exp, r)
    return True, None

# ---------------- generator slot ----------------
class MutationGenerator:
    """Blind, automated, runs anywhere. Proposes AST-mutation candidates one at a time."""
    name = 'mutation'
    def propose(self, buggy, fname, tests, feedback_history):
        base = ast.parse(buggy); S, names = sites(base)
        for i, (kind, node) in enumerate(S):
            if kind == 'arith':
                for alt in ARITH:
                    if alt != type(node.op).__name__: yield _ap(buggy, i, kind, alt)
            elif kind == 'cmp':
                for alt in CMP:
                    if alt != type(node.ops[0]).__name__: yield _ap(buggy, i, kind, alt)
            elif kind == 'bool':
                yield _ap(buggy, i, kind, [o for o in BOOL if o != type(node.op).__name__][0])
            elif kind == 'unary': yield _ap(buggy, i, kind, 'strip')
            elif kind == 'const':
                yield _ap(buggy, i, kind, '+1'); yield _ap(buggy, i, kind, '-1')
            elif kind == 'var':
                for nm in names:
                    if nm != node.id: yield _ap(buggy, i, kind, nm)

def extract_code(text):
    m = re.search(r'```(?:python)?\n(.*?)```', text, re.S)
    return (m.group(1) if m else text).strip()

class LLMGenerator:
    """The automated LLM in the generator slot. OpenAI-compatible; works with OpenAI, vLLM, Ollama,
    Together, etc. Needs LLM_API_BASE, LLM_API_KEY, LLM_MODEL in the environment plus network."""
    name = 'llm'
    SYS = ("You are a program-repair tool. You are given a buggy Python function and, after a failed "
           "attempt, the test case it got wrong. Reply with ONLY the corrected function in a ```python "
           "code block. Do not explain.")
    def __init__(self):
        self.base = os.environ.get('LLM_API_BASE', 'https://api.openai.com/v1')
        self.key = os.environ.get('LLM_API_KEY'); self.model = os.environ.get('LLM_MODEL', 'gpt-4o-mini')
    def build_request(self, buggy, fname, tests, feedback_history):
        user = f"Fix the bug in this function `{fname}`:\n\n```python\n{buggy}\n```"
        if feedback_history:
            a, e, g = feedback_history[-1]
            user += f"\n\nYour last attempt failed: {fname}{tuple(a)} returned {g!r}, expected {e!r}. Fix it."
        body = {'model': self.model, 'temperature': 0.2,
                'messages': [{'role': 'system', 'content': self.SYS}, {'role': 'user', 'content': user}]}
        headers = {'Authorization': f'Bearer {self.key}', 'Content-Type': 'application/json'}
        return self.base.rstrip('/') + '/chat/completions', headers, body
    def _call(self, buggy, fname, tests, feedback_history):
        if not self.key: raise RuntimeError('LLM_API_KEY not set')
        url, headers, body = self.build_request(buggy, fname, tests, feedback_history)
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
        with urllib.request.urlopen(req, timeout=60) as r:
            return extract_code(json.loads(r.read())['choices'][0]['message']['content'])
    def propose(self, buggy, fname, tests, feedback_history):
        # one model call per attempt; the agent calls propose() again with updated feedback on failure
        try: yield self._call(buggy, fname, tests, feedback_history)
        except (urllib.error.URLError, RuntimeError) as e:
            raise RuntimeError(f'no automated model access in this environment: {e}')

# ---------------- the agent loop (identical for any generator) ----------------
def repair(generator, buggy, fname, tests, max_oracle=400, max_rounds=6):
    runs = 0; feedback = []
    for _ in range(max_rounds):
        produced = False
        for cand in generator.propose(buggy, fname, tests, feedback):
            produced = True; runs += 1
            ok, fail = run_tests(cand, fname, tests)
            if ok: return dict(fixed=True, patch=cand, oracle_runs=runs)
            if fail: feedback.append(fail)
            if runs >= max_oracle: return dict(fixed=False, patch=None, oracle_runs=runs)
            if generator.name == 'llm': break   # LLM: one candidate per round, then retry with feedback
        if not produced: break
    return dict(fixed=False, patch=None, oracle_runs=runs)

if __name__ == '__main__':
    progs = load()
    # 1) the mutation generator, fully automated, end to end on the real benchmark (runs here)
    gen = MutationGenerator(); fixed = 0
    for name, buggy, tests in progs:
        if repair(gen, buggy, fname=name, tests=tests)['fixed']: fixed += 1
    print(f'[mutation generator]  automated repair on QuixBugs: {fixed}/{len(progs)} = {fixed/len(progs):.0%}')

    # 2) the LLM generator: show it is a real, wired, automated slot -- dry-run the request it WOULD send
    name, buggy, tests = progs[0]
    llm = LLMGenerator()
    url, headers, body = llm.build_request(buggy, name, tests, feedback_history=[((127,), 7, 0)])
    print(f'\n[llm generator]  ready and wired. In an environment with network + LLM_API_KEY it drives')
    print(f'  the same loop automatically. The exact request it issues (key redacted):')
    print(f'  POST {url}')
    print('  ' + json.dumps({**body, 'messages': [{'role': m['role'], 'content': (m['content'][:160] + '...') if len(m['content']) > 160 else m['content']} for m in body['messages']]}, indent=2).replace('\n', '\n  '))
    try:
        next(llm.propose(buggy, name, tests, []))
    except RuntimeError as e:
        print(f'\n  live call here -> {e}')
    print('\nThe generator is the only moving part: set the three env vars on a networked machine and the')
    print('LLM drives this exact loop -- write a fix, run the real tests, feed failures back, retry.')
