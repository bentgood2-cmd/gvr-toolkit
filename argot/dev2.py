import time, pickle, random, sys
from dev import load; import extract as E; from lang import *
m=load('model'); ex=E.extract(m); t=time.time(); L=Language(ex)
print(round(time.time()-t),'s prims',list(L.prims),'bits',round(L.bits),'raw',round(L.raw_bits),'closure',len(L.closure),'unique',len(L.one),'nop',iname(L.nop))
for w in ['+7','-7','*3','*0','*22']: print(w,'=',L.spell(L.surface[IDX[w]]))
src='''
def step { *3 +1 }          # one step of a scrambler
repeat 1000000 { step }
'''
tr=L.parse(src); c=L.compile(tr); print(L.show(c)); print(L.execute(m,c,[1,2,3]), L.interp(L.fn(tr),[1,2,3]))
src='repeat 5 { when 4 { +9 } else { *2 +1 } }'
tr=L.parse(src); c=L.compile(tr); print(L.show(c)); xs=list(range(23)); a,n=L.execute(m,c,xs); 
def truth(x):
    for _ in range(5): x=(x+9)%23 if x==4 else (2*x+1)%23
    return x
print(a==[truth(x) for x in xs]==L.interp(L.fn(tr),xs), n)
r=random.Random(0); ok=[i for i in range(69) if iname(i)!='*0']
for n in (3,12,48):
    P_=[[r.choice(ok) for _ in range(n)] for _ in range(300)]; xs=[r.randrange(23) for _ in P_]
    def T(p,x):
        for i in p:
            o,y=INSTR[i]; x=(x+y)%23 if o==0 else (x-y)%23 if o==1 else x*y%23
        return x
    g=[T(p,x) for p,x in zip(P_,xs)]
    nat=[L.native(L.fn([('f','',L.surface[i]) for i in p]))[0] for p in P_]
    a=L.pass_(m,[L.by_print[x] for x in xs],nat)
    print(n, 'native',np.mean(a==g),'cpu',np.mean(np.array(latent_cpu(L,m,P_,xs))==g),'text',np.mean(np.array(text_chain(L,m,P_,xs)[0])==g))
