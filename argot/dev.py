import sys, json, torch, time, numpy as np
from argot_model import GPT
import extract as E
R='/home/claude/bentgood2-cmd/gvr-toolkit/neuralese-translator/'
def load(n):
    m=GPT(); m.load_state_dict(torch.load(R+f'results/{n}.pt')); return m.eval()
if __name__=='__main__':
    for n in sys.argv[1:]:
        m=load(n); t=time.time()
        try:
            l=E.extract(m); dev=[tuple(p) for p in json.load(open(R+'data/dev.json'))]
            L,a=E.run(m,dev); print(n,'out',l['out'])
            f=None if l['entry'] is not None else E.read_state(l,0,L[0])
            print(n,'predicts model', (E.predict(l,dev,f)==a).mean())
        except E.Abstain as e: print(n,'ABSTAIN',e)
        print(round(time.time()-t),'s')
