import random,numpy as np,warnings,logging; warnings.filterwarnings('ignore'); logging.disable(logging.WARNING)
from fast import *; import words; from words import *; M=load(); r=random.Random(3)
def prob(sig,hi=60):
    while 1:
        a=r.randint(1,hi); ops=[(o,r.randint(1,20) if o!='*' else r.randint(2,5)) for o in sig]; v=[a]
        for o,x in ops: v.append(F[o](v[-1],x))
        if min(v)>0 and max(v)<=hi: return a,ops,v[1:]
P=[prob([r.choice('+-') for _ in range(3)]) for _ in range(800)]
for nm,W in (('dev',DEV),('stickers',NEW[:1]),('birds',NEW[1:])):
    L,a=go(M,[text(x,o,r,W) for x,o,_ in P]); ok=a==np.array([p[2][2] for p in P])
    x=np.array([[p[0]]+[q[1] for q in p[1]] for p in P]); dup=np.array([len(set(q))<4 for q in x]); m1=np.array([1 in q for q in x]); a1=x[:,0]<=1
    print(nm,'acc',ok.mean().round(3),'dup operands',ok[dup].mean().round(3),'distinct',ok[~dup].mean().round(3),'has 1',ok[m1].mean().round(3),'no 1 & distinct',ok[~m1&~dup].mean().round(3))
    if nm=='dev': print([(P[i][0],P[i][1],P[i][2],int(a[i])) for i in np.where(~ok)[0][:14]])
Ws=[' His marble collection then grows to {x} times its size.',' Then his number of marbles is multiplied by {x}.',' Then a magician makes his number of marbles {x} times as large.',' Then he ends up with {x} times as many marbles.']
for w in Ws:
    D=[dict(DEV[0],**{'*':[w]})]; o=[]
    for sig in ('*++','*-+','+*-','-*+','++*','+-*'):
        Q=[prob(sig) for _ in range(60)]; _,a=go(M,[text(x,q,r,D) for x,q,_ in Q]); o.append((sig,float(np.mean(a==np.array([p[2][2] for p in Q])).round(2))))
    print(w,o)
