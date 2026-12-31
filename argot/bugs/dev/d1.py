import pickle,numpy as np,torch; from lang13 import *; from board import *
D=Data('../alone/dev_games.npz'); M=O('championship_model.pth'); rd,Ql,Qs=self_taught(D,M,np.arange(9400,9500),np.arange(8500)); pickle.dump(Qs,open('/tmp/Qs.pkl','wb')); 
te=np.arange(9500,10000); V=reader(thoughts(M,D.T,np.arange(8500,9000),6),D.B[8500:9000])(thoughts(M,D.T,te,6)); torch.save(V,'/tmp/V2.pt')
from collections import defaultdict; C=defaultdict(lambda:np.zeros(4))
for k in range(4,54):
    pr=D.B[te,k-1]; x=D.T[te,k]; own=torch.where(torch.tensor(D.who[te,k]!=D.who[te,k-1])[:,None],1.,-1.)      # a pass leaves the same player to move
    nx=Qs.step(pr,x).numpy(); 
    for i,g in enumerate(te):
        b=[int(a) for a in D.abs[g,k-1]]; m=int(SQ_[x[i]-1]); p=int(D.who[g,k-1])
        if D.who[g,k]==p: continue
        runs=[]
        for d,ray in enumerate(RAY[m]):
            r=[]
            for s in ray:
                if b[s]==-p: r.append(s)
                else:
                    if b[s]==p and r: runs.append((d,r))
                    break
        fl={s:(d,len(r),j) for d,r in runs for j,s in enumerate(r)}
        for s in range(64):
            if not b[s] or s==m: continue
            t=float(D.B[g,k,s]); h=float(V[i,k,s])*t>0; hp=float(V[i,k-1,s])*float(pr[i,s])>0; ok=nx[i,s]*t>0
            if s in fl: key=('capture','run',min(fl[s][1],4),'place',min(fl[s][2],3)); C[('capture',)]+= [1,ok,h,hp]; C[('dirs',min(len(runs),3))]+=[1,ok,h,hp]; C[('dir',fl[s][0]%4)]+=[1,ok,h,hp]
            else: key=('stays','mine' if b[s]==p else 'yours'); 
            C[key]+=[1,ok,h,hp]
print('kind | count | rules right from a true board | reading right after | reading right before')
for k in sorted(C,key=str): v=C[k]; print(k,int(v[0]),*(v[1:]/v[0]).round(3))
