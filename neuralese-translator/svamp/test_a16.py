"""audit16 == audit14 row for row (GPT-2, GSM8k dev 230-239)."""
import sys; sys.path.insert(0, '/home/claude/svamp_round'); sys.path.insert(0, '/home/claude/codi_gpt2')
import gpt2_shim, json
import audit14 as Q, audit16 as S, codi_model as C
M = C.load(); ids = json.load(open('/home/claude/codi_real/splits.json'))['dev'][230:240]
Q.audit14(M, ids, '/tmp/q14.json'); S.audit16(M, ids, '/tmp/q16.json')
assert json.load(open('/tmp/q14.json')) == json.load(open('/tmp/q16.json'))
print('ALL PASS')
