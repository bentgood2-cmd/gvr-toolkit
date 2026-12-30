"""Development check: language layer on an operator with no human name (a different permutation from the one the fresh model is trained on)."""
import time, random, numpy as np
from lang import *
S=list(range(23)); random.Random(5).shuffle(S)
f=lambda o,x,y:(x+y)%23 if o==0 else (x-y)%23 if o==1 else (S[x]+y)%23
D=np.array([[f(o,s,y) for o,y in INSTR] for s in range(23)])
t=time.time(); L=Language(dict(N=23,D=D,out=np.arange(23),loader={}))
print(round(time.time()-t),'s',list(L.prims),round(L.bits),round(L.raw_bits),'closure',len(L.closure)); print(L.spell(L.surface[IDX['*7']]))
tr=L.parse('repeat 1000 { *3 +1 }'); c=L.compile(tr); print(len(c))
