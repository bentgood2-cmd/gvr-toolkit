"""Checks the learner's logic on an exact simulator standing in for an agent (no network)."""
from xf import *; from bigworld import *; import torch
class Sim:
    def __init__(s,w): s.w=w; s.NI,s.NQ=w.NI,w.NQ
    def start(s,S): return S.copy()
    def go(s,v,O):
        for k in range(O.shape[1]): v=s.w.step(v,np.asarray(O)[:,k])
        return v
    def answers(s,v,qs=None): return np.stack([s.w.tok[q,v[:,q]] for q in (range(6) if qs is None else qs)],1)
    def text(s,S): return torch.tensor(np.concatenate([np.full((len(S),2),3)]+[s.w.tok[f][S[:,f]][:,None] for f in range(6)],1))
def score(w,A,X,seed=5,n=4000,k=8):
    """Truth is used here only. Predict k-step sequences from the opening sentence alone."""
    g=np.random.default_rng(seed); S=w.starts(n,g); O=g.integers(0,w.NI,(n,k)); Z=read_start(X,A.text(S).numpy()); a=A.answers(A.go(A.start(S),O)); T=S
    for j in range(k): T=w.step(T,O[:,j]); Z=step(X,Z,O[:,j])
    t=np.stack([w.tok[f,T[:,f]] for f in range(6)],1); inv=[{v:t_ for t_,v in d.items()} for d in X.L.val]; p=np.stack([np.array([inv[f].get(z,-1) for z in Z[:,f]]) for f in range(6)],1); return dict(agent=(a==t).mean(),language=(p==t).mean(),predicts_agent=(p==a).mean())
def rules_right(w,X):
    """Does each learned rule read exactly the parts the true rule reads? The switch may be renamed by the experiment."""
    ok=n=0; bad=[]
    for i,(t,es) in enumerate(w.I):
        true={f:set(ps) for f,ps,_ in es}
        for f in range(min(X.nf,7)):
            n+=1; T=true.get(f,{f}); G=set(X.rule[i,f][0]); idle=X.keeps[i,f] and f not in true; good=idle or (f in true and G==T) or (f in true and X.keeps[i,f] and all((tb==np.arange(len(tb))).all() for ff,ps,tb in es if ff==f and ps==(f,))); ok+=good
            if not good: bad.append((t,f,sorted(G),sorted(T)))
    return ok,n,bad
if __name__=='__main__':
    import time
    for seed in range(12):
        t=time.time(); w=Big(seed); A=Sim(w); L=Learner(A,1); X=L.learn(); M=words(X,A); print(seed,'parts',X.size,'tests',[([w.I[i][0] for i in o],q) for o,q in L.tests]); print('language',round(score(w,A,X)['language'],4),rules_right(w,X),round(time.time()-t),'s',flush=True)
