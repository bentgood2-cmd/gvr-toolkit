import pickle; from lang13 import *; from board import *; from collections import defaultdict
D=Data('../alone/dev_games.npz'); M=O('championship_model.pth'); Qs=pickle.load(open('/tmp/Qs.pkl','rb')); Qt,Qn=pickle.load(open('/tmp/Qt.pkl','rb')); te=np.arange(9500,10000); V=torch.load('/tmp/V2.pt'); C=defaultdict(lambda:np.zeros(6)); K=defaultdict(list)
with torch.no_grad(): P=torch.cat([M.rest(M.upto(D.T[te[a:a+250]],0),0) for a in (0,250)]).log_softmax(-1).numpy()
rng=np.random.default_rng(0)
for k in range(4,54):
    pr=D.B[te,k-1]; x=D.T[te,k]; n=[q.step(pr,x).numpy() for q in (Qs,Qt,Qn)]
    for i,g_ in enumerate(te):
        b=[int(a) for a in D.abs[g_,k-1]]; b2=[int(a) for a in D.abs[g_,k]]; m=int(SQ_[x[i]-1]); p=int(D.who[g_,k-1]); q=int(D.who[g_,k])
        if q==p: continue
        kind={}
        for ray in RAY[m]:
            r=[]; end='edge'
            for s in ray:
                if b[s]==-p: r.append(s)
                else: end='mine' if b[s]==p else 'gap'; break
            for j,s in enumerate(r): kind[s]=('flips' if end=='mine' else 'open line, '+end,min(j+1,3))
            for s in ray:
                if s not in kind and b[s]==-p: kind[s]=('same line, blocked',0)
        L=set(legal(b2,q)); 
        for s in range(64):
            if b[s]!=-p: continue
            kd=kind.get(s,('not in line',0)); t=float(D.B[g_,k,s]); C[kd]+=[1]+[a[i,s]*t<0 for a in n]+[float(V[i,k,s])*t<0,float(V[i,k-1,s])*float(pr[i,s])<0]
            if kd[0]!='flips' and rng.random()<.35:
                bb=b2[:]; bb[s]=-bb[s]
                for a in set(legal(bb,q))-L: K[kd].append(P[i,k,TOK[a]])
print('opponent disc is... | n | wrong: model rules | trees true boards | trees random noise | reading after | reading before || illegal moves that need this false flip: >1%')
for kd in sorted(C,key=lambda a:-C[a][0]): v=C[kd]; e=np.array(K[kd]) if K[kd] else np.array([0.]); print(kd,int(v[0]),*(v[1:]/v[0]).round(3),'||',len(e),(e>np.log(.01)).mean().round(3))
