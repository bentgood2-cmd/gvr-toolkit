import json; from xc4 import *
try: X = extract(LM('coconut'), 9201, shuffle=True); R = f'ACCEPTED {X.N}'
except Abstain as e: R = f'refused: {e}'
json.dump({'coconut shuffled thoughts': R}, open('r4b_control.json', 'w')); print(R)
