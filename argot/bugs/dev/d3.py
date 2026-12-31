import sys,time,pickle; from lang13 import *; from fix import *
D=Data('../alone/dev_games.npz'); M=O('championship_model.pth'); pool=np.arange(2500); te=np.arange(9500,10000); t0=time.time(); lp,fp=table(D,pool); lt,ft=table(D,te); pickle.dump((lp,fp,lt,ft),open('/tmp/tab.pkl','wb')); P0=probs(M,D.T,te); print(time.time()-t0,'share after long',(ft>=3).mean(),'as is',score(P0,lt,ft),flush=True)
Pp=probs(M,D.T,pool); im=1-(Pp*lp).sum(-1); r=np.random.default_rng(0); n=1500
S=dict(long=np.argwhere(fp>=3),random=np.argwhere(fp>=0),short=np.argwhere(fp<=1),hard=np.argwhere(im>np.quantile(im,.95)))
for lr in (3e-5,1e-4):
    for nm,p in S.items():
        q=p[r.permutation(len(p))[:n]]; N=teach(M,D.T,pool,lp,q,lr=lr); print(lr,nm,len(p),score(probs(N,D.T,te),lt,ft,P0),int(time.time()-t0),flush=True)
