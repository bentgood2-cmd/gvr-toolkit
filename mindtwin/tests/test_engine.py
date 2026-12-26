"""Engine checks on a real llama.cpp run. Usage: test_engine.py ENGINE MODEL.gguf"""
import json, subprocess, sys, threading, queue
bad = 0
def check(n, ok, info=''):
    global bad; bad += not ok; print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else f'   {info}'))
class E:
    def __init__(s, *a):
        s.p = subprocess.Popen([sys.argv[1], '-m', sys.argv[2], '-t', '2', *a], stdin=-1, stdout=-1, text=True, encoding='utf-8'); s.q = queue.Queue()
        threading.Thread(target=lambda: [s.q.put(json.loads(l)) for l in s.p.stdout] + [s.q.put({'ev': 'EXIT'})], daemon=True).start(); s.ready = s.wait('ready')[-1]
    def send(s, **k): s.p.stdin.write(json.dumps(k) + '\n'); s.p.stdin.flush()
    def wait(s, *evs):
        out = []
        while True:
            e = s.q.get(timeout=120); out.append(e)
            if e['ev'] in evs: return out
            if e['ev'] in ('EXIT', 'fatal'): raise SystemExit(f'engine died: {e}')
def toks(ev): return [e for e in ev if e['ev'] == 'tok']
a = E('-e', '2'); L = a.ready['layers']; last = L[-1]
check('last layer always watched', last == a.ready['n_layer'] - 1)
a.send(cmd='ask', text='hello world, count for me', max=30); ev = a.wait('done'); t = toks(ev); ids = [x['id'] for x in t]
c = next(e for e in ev if e['ev'] == 'check'); check('lens on last layer = the model\'s own output', c['ok'] and c['kl'] < 1e-3, c)
check('last layer\'s top word is always the word said', all(x['layers'][-1]['top'][0][0] == x['id'] for x in t))
check('each token has every layer', all([r['l'] for r in x['layers']] == L for x in t))
mid = t[10]; w = mid['layers'][-1]['top'][0]
a.send(cmd='poke', pos=mid['pos'], layer=last, word=w[0], run=8); p = a.wait('poke')[-1]
check('twin sees what the active mind saw', p['next_id'][0] == mid['id'] and abs(p['word_p'][0] - w[2]) < 2e-3, p['word_p'])
check('unpoked twin says the same as the active mind', p['says'][0] == ''.join(x['text'] for x in t[10:18]), (p['says'][0], ''.join(x['text'] for x in t[10:18])))
check('removing the word at the last layer lowers it', p['word_p'][1] < p['word_p'][0], p['word_p'])
a.send(cmd='poke', pos=mid['pos'], layer=L[1], word=w[0], mode='push', force=2, run=0); p2 = a.wait('poke')[-1]
check('pushing a word in raises it', p2['word_p'][1] > p2['word_p'][0], p2['word_p'])
check('layers before the poke are untouched, later ones move', all(m['kl'] < 1e-6 for m in p2['map'] if m['l'] < L[1]) and all(m['kl'] > 1e-4 for m in p2['map'] if m['l'] >= L[1]), [m['kl'] for m in p2['map']])
a.send(cmd='poke', pos=t[2]['pos'], layer=L[0], word=5, run=4); p3 = a.wait('poke')[-1]
check('twin can rewind further back', p3['next_id'][0] == t[2]['id'])
a.send(cmd='poke', pos=t[-2]['pos'], layer=L[0], word=5, run=0); check('and forward again', a.wait('poke')[-1]['next_id'][0] == t[-2]['id'])
a.send(cmd='mirror', pos=mid['pos']); m = a.wait('mirror')[-1]; r = m['rows'][-1]
check('mirror at last layer reproduces the thought exactly', r['same'] and r['kl'] < 1e-3, r)
check('without a mirror the blank twin does not know it', m['cold']['kl'] > 0.05, m['cold'])
check('mirror gets closer towards the last layer', m['rows'][-1]['kl'] <= m['rows'][0]['kl'], [x['kl'] for x in m['rows']])
a.send(cmd='poke', pos=99999, layer=0, word=1); check('bad poke refused', a.wait('error', 'poke')[-1]['ev'] == 'error')
a.send(cmd='poke', pos='x'); check('malformed command survives', a.wait('error', 'poke')[-1]['ev'] == 'error')
a.send(cmd='new'); a.wait('reset'); a.send(cmd='live', layer=last)
a.send(cmd='ask', text='hello world, count for me', max=30)
for _ in range(3): a.send(cmd='poke', pos=6, layer=L[1], word=9, run=3)
a.send(cmd='mirror', pos=6)
ev = a.wait('done'); t2 = toks(ev)
check('poking while it talks never changes what the active mind says', [x['id'] for x in t2] == ids)
check('pokes really happened mid-answer', sum(e['ev'] in ('poke', 'mirror') for e in ev) == 4)
check('live mirror at the last layer matches every word', all(x['mirror']['same'] for x in t2))
a.send(cmd='live', layer=-1); a.send(cmd='ask', text='and again', max=5); t3 = toks(a.wait('done'))
check('second question continues the conversation', len(t3) > 0 and t3[0]['pos'] > t2[-1]['pos'] and not t3[0]['mirror'])
a.send(cmd='ask', text='long', max=2000); a.wait('tok'); a.send(cmd='stop'); check('stop works', a.wait('done')[-1]['why'] == 'stopped')
s = E('-c', '200'); s.send(cmd='ask', text='x ' * 400, max=5); check('too long a question is refused', s.wait('error', 'done')[-1]['ev'] == 'error')
s.send(cmd='ask', text='hi', max=500); check('full context ends cleanly', (lambda e: e.get('why') in ('full', 'done'))(s.wait('done', 'error')[-1]))
a.p.stdin.close(); check('exits when the page closes', a.p.wait(20) == 0); s.p.kill()
print('ALL PASS' if not bad else f'{bad} FAILED'); sys.exit(bool(bad))
