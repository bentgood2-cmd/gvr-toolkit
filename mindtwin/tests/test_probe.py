"""Testbed engine checks. Usage: test_probe.py ENGINE MODEL.gguf"""
import sys, os
sys.argv = sys.argv[:3]; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_engine.py')).read().split('def toks(')[0]; exec(src)
import math
a = E('-e', '2'); L = a.ready['layers']; last = L[-1]
a.send(cmd='words', words=[' Paris', ' France', ' dog', 'x']); ids = a.wait('words')[-1]['ids']; P, F, D = ids[0][0], ids[1][0], ids[2][0]
check('words become token ids', len(ids) == 4 and all(ids))
Q = dict(cmd='probe', q='What is the capital of the country where the tower stands?', prefill='The answer is', track=[P, F, D])
a.send(**Q, read=True, mirror=True, runs=[{'kind': 'sham'}, {'kind': 'erase', 'words': [F], 'lo': 0, 'hi': last}, {'kind': 'erase', 'words': [F, P], 'lo': 1, 'hi': 3}, {'kind': 'poke', 'word': F, 'layer': L[1], 'seed': 3}, {'kind': 'sham'}, {'kind': 'erase', 'words': [F], 'lo': 5, 'hi': 1}])
r = a.wait('probe', 'error')[-1]; check('probe answers', r['ev'] == 'probe', r); R = r['runs']
check('lens agrees with the model', r['kl_check'] < 1e-3); check('sham run changes nothing', R[0]['kl'] < 1e-6 and R[4]['kl'] < 1e-6, (R[0], R[4]))
check('erasing touches every question token at every layer in the band', R[1]['rows'] == (r['n'] - r['q_from']) * (last + 1) - 0 or R[1]['rows'] == (r['n'] - r['q_from']) * last + 1, (R[1]['rows'], r['n'], r['q_from']))
check('erasing in a narrower band touches only that band', R[2]['rows'] == (r['n'] - r['q_from']) * 3, R[2])
check('erasing really changes the output', R[1]['kl'] > 1e-5); check('an empty band is a no-op', R[5]['kl'] < 1e-6 and R[5]['rows'] == 0, R[5])
check('only the question is edited, not the preamble', 5 < r['q_from'] < r['n'] - 5, r['q_from'])
check('readings for every layer and word', [x['l'] for x in r['read']] == L and all(len(x['logit']) == 3 for x in r['read']))
check('mirror at the last layer reproduces it', abs(r['mirror'][-1]['lp'][0] - r['lp'][0]) < 1e-2)
a.send(**Q, runs=[{'kind': 'erase', 'words': [F], 'lo': 0, 'hi': last}]); r2 = a.wait('probe')[-1]
check('same question again gives the same numbers', max(abs(x - y) for x, y in zip(r['lp'] + R[1]['lp'], r2['lp'] + r2['runs'][0]['lp'])) < 1e-4)
a.send(**{**Q, 'q': 'Say dog.'}); r3 = a.wait('probe')[-1]; a.send(**Q); r4 = a.wait('probe')[-1]
check('other questions in between leave no trace', max(abs(x - y) for x, y in zip(r['lp'], r4['lp'])) < 1e-4 and r3['lp'] != r['lp'])
# answer scoring: take a word the model really writes, in whatever case and pieces, and check it is found and scored
a.send(**Q, want='zzz', runs=[]); r5 = a.wait('probe')[-1]; check('a word it did not say is not right', not r5['right'] and r5['pieces'] == 0 and 'ans' not in r5, r5)
import re
found = 0
for k in range(400):
    if found and k > 5: break
    q = f'Tell me word {k * 7919}.'
    a.send(**{**Q, 'q': q}, want='zzz', runs=[]); said = a.wait('probe')[-1]['said']; m = re.match(r'[^A-Za-z0-9]*([A-Za-z0-9]+)(?![^\x00-\x7f])', said)
    if not m: continue
    w = m.group(1)
    if k > 5 and len(w) < 9: continue                                    # hunting for a long run of letters made of several pieces
    a.send(**{**Q, 'q': q}, want=w.swapcase(), runs=[{'kind': 'erase', 'words': [F], 'lo': 5, 'hi': 1}, {'kind': 'erase', 'words': [F], 'lo': 0, 'hi': last}]); y = a.wait('probe')[-1]; found += y['pieces'] > 1
    check(f'finds its own word {w!r} in {y["pieces"]} pieces; no-op edit costs nothing', y['right'] and y['ans'] < 0 and abs(y['ans'] - y['runs'][0]['ans']) < 1e-4 and y['ans'] != y['runs'][1]['ans'], y)
    if len(w) > 2: a.send(**{**Q, 'q': q}, want=w[:-1], runs=[]); check('  part of a word does not count', not a.wait('probe')[-1]['right'])
check('split words were really tested', found > 0)
a.send(**Q, head='Some examples here. ', tail=' Reply.', runs=[{'kind': 'erase', 'words': [F], 'lo': 0, 'hi': 1}]); y = a.wait('probe')[-1]; check('examples before the question are never edited', y['q_from'] > r['q_from'] and y['runs'][0]['rows'] == 2 * (y['n'] - y['q_from']), (y['q_from'], r['q_from']))
a.send(**{**Q, 'track': [-5]}); check('bad word id refused', a.wait('error', 'probe')[-1]['ev'] == 'error')
a.send(cmd='ask', text='hello', max=12); ev = a.wait('done'); t = [e for e in ev if e['ev'] == 'tok']; a.send(cmd='poke', pos=t[5]['pos'], layer=L[0], word=9, run=4); p = a.wait('poke')[-1]
check('live page still correct after a probe', p['next_id'][0] == t[5]['id'] and p['says'][0] == ''.join(x['text'] for x in t[5:9]))
a.p.kill(); print('ALL PASS' if not bad else f'{bad} FAILED'); sys.exit(bool(bad))
