import random,numpy as np,torch,warnings; warnings.filterwarnings('ignore')
from rt import *; M=load(); m,prj,tok=M; r=random.Random(1)
OPS={'+':[" He buys {x} more marbles."," He finds {x} more marbles."],'-':[" He gives away {x} marbles."," He loses {x} marbles."],'*':[" His marble collection then grows to {x} times its size."]}
f={'+':lambda v,x:v+x,'-':lambda v,x:v-x,'*':lambda v,x:v*x}
def text(a,ops): return f"Sam has {a} marbles."+''.join(r.choice(OPS[o]).format(x=x) for o,x in ops)+" How many marbles does Sam have now?"
def make(sig,n):
    P=[]
    while len(P)<n:
        a=r.randint(2,30); ops=[(o,r.randint(2,20) if o!='*' else r.randint(2,6)) for o in sig]; v=[a]
        for o,x in ops: v.append(f[o](v[-1],x))
        if min(v)>0 and max(v)<200 and len({*v,*[x for _,x in ops]})==len(v)+len(ops): P.append((a,ops,v[1:]))
    return P
def lens(L,k): return np.array([number(tok.decode([int(i)])) for i in m.lm_head(L[:,k])[:,:ORI].argmax(-1)])
n=150; pi=np.roll(np.arange(n),1)
for sig in ['++','+-','-+','+*','*+','*-','+++','+-+','-+-','+*-','*+-','++++']:
    P=make(sig,n); tx=[text(a,o) for a,o,_ in P]; L,ans=run(M,tx); V=np.array([p[2] for p in P])
    print(sig,'acc',np.mean(ans==V[:,-1]).round(2),'lens',[[float(np.mean(lens(L,k)==V[:,j]).round(2)) for j in range(V.shape[1])] for k in range(6)])
    if len(sig)<=3:
        for ks in [(0,2,4),(0,1,2,3),(0,1,2,3,4),(4,),(4,5),(0,1,2,3,4,5)]+([(0,),(0,1),(2,3,4),(2,4)] if len(sig)==3 else []):
            _,b=run(M,tx,{k:L[pi,k] for k in ks}); o=[]
            for j in range(len(sig)-1):   # donor's v_{j+1}, recipient's remaining ops
                w=V[pi,j].copy()
                for q in range(j+1,len(sig)): w=np.array([f[P[i][1][q][0]](w[i],P[i][1][q][1]) for i in range(n)])
                o.append(round(float(np.mean(b==w)),2))
            print('   write',ks,'as v1..',o,'kept',round(float(np.mean(b==ans)),2),'donor answer',round(float(np.mean(b==ans[pi])),2),flush=True)
