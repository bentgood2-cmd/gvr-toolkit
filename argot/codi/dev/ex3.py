import time,random,numpy as np,torch,warnings; warnings.filterwarnings('ignore')
import logging; logging.disable(logging.WARNING)
from fast import *; from words import *; M=load(); r=random.Random(2)
def prob(sig,hi=60):
    while 1:
        a=r.randint(1,hi); ops=[(o,r.randint(1,20) if o!='*' else r.randint(2,5)) for o in sig]; v=[a]
        for o,x in ops: v.append(F[o](v[-1],x))
        if min(v)>0 and max(v)<=hi: return a,ops,v[1:]
P=[prob([r.choice(OPS) for _ in range(3)]) for _ in range(400)]; tx=[text(a,o,r) for a,o,_ in P]; V=np.array([p[2] for p in P])
s=time.time(); L,a=go(M,tx); print('fast',time.time()-s); s=time.time(); _,b=run(M,tx); print('slow',time.time()-s,'agree',np.mean(a==b),'acc',np.mean(a==V[:,2]))
sig=np.array([''.join(o for o,_ in p[1]) for p in P]); 
for z in sorted(set(sig)): print(z,(sig==z).sum(),round(np.mean((a==V[:,2])[sig==z]),2),end=' | ')
print()
pi=np.random.RandomState(0).permutation(400)
fin=lambda w,j:np.array([(lambda v:v)( __import__('functools').reduce(lambda u,o:F[o[0]](u,o[1]),P[i][1][j:],w[i])) for i in range(400)])
def rep(n,b,w): print(n,round(np.mean(b==w),3))
_,b=go(M,tx,{0:L[pi,0]}); rep('v1 thought0 -> slot0',b,fin(V[pi,0],1))
_,b=go(M,tx,{0:L[pi,2]}); rep('v2 thought2 -> slot0 (cross)',b,fin(V[pi,1],1))
_,b=go(M,tx,{2:L[pi,2],4:L[pi,4]}); rep('v2 own slots',b,fin(V[pi,1],2))
_,b=go(M,tx,{2:L[pi,2],4:L[pi,2]}); rep('v2 thought2 -> 2,4',b,fin(V[pi,1],2))
_,b=go(M,tx,{2:L[pi,0],4:L[pi,0]}); rep('v1 thought0 -> 2,4 (cross)',b,fin(V[pi,0],2))
s=time.time(); S=probe(M,tx[:16],L[:40,0],(0,)); print('probe rate',640/(time.time()-s))
w=np.array([[__import__('functools').reduce(lambda u,o:F[o[0]](u,o[1]),P[j][1][1:],V[i,0]) for j in range(16)] for i in range(40)]); print('probe right',np.mean(S==w), 'by probe',np.mean(S==w,axis=0).round(2))
