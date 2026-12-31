import sys,time,pickle; from lang13 import *; from fix import *
D=Data('../alone/dev_games.npz'); M=O('championship_model.pth'); te=np.arange(9500,10000); t0=time.time(); lp,fp,lt,ft=pickle.load(open('/tmp/tab.pkl','rb')); P0=probs(M,D.T,te); n=1500; pool=np.arange(n); lp,fp=lp[:n],fp[:n]; Pp=probs(M,D.T,pool); Q=lessons(Pp,lp); print('as is',score(P0,lt,ft,P0),flush=True); r=np.random.default_rng(0)
def rnd(k): m=np.zeros(fp.shape,bool); 
long_=fp>=3; cnt=long_.sum(1); rm=np.zeros_like(long_); sm=np.zeros_like(long_)
for i in range(n): rm[i,r.permutation(50)[:cnt[i]]]=1; c=np.where(fp[i]<=1)[0]; sm[i,r.permutation(c)[:cnt[i]]]=1
for lr,nm,m in ((5e-5,'long',long_),(5e-5,'random',rm),(1.5e-4,'long',long_),(1.5e-4,'random',rm),(5e-5,'short',sm),(1.5e-4,'every',np.ones_like(rm)),(5e-5,'every',np.ones_like(rm))):
    N=teach(M,D.T,pool,Q,m,lr=lr); print(lr,nm,int(m.sum()),score(probs(N,D.T,te),lt,ft,P0),int(time.time()-t0),flush=True)
