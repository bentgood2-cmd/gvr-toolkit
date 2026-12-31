import sys; from c2 import *; from sklearn.tree import DecisionTreeRegressor as DT
class Trees:
    """one small tree per move x slot: how likely the slot is flipped, given which slots are mine and yours"""
    def __init__(s,prev,target,n,leaf=40,atten=None,rows=None):
        P=torch.cat([S0.expand(n,1,64),prev[:n,:-1]],1).numpy(); X=np.concatenate([P>0,P<0],-1).astype(np.float32).reshape(-1,128); sg=np.sign(P).reshape(-1,64); y=target[:n].numpy().reshape(-1,64); x=T[:n].numpy().reshape(-1); s.t={}; o=(sg!=0)
        c=y*-sg; s.a=np.ones(64) if atten is None else atten
        for m in range(1,61):
            r=np.where(x==m)[0]; Xm=X[r]; L=[]
            for j in range(64):
                q=o[r,j]
                if q.sum()<2*leaf or SQ_[m-1]==j: L.append(None); continue
                L.append(DT(min_samples_leaf=leaf,min_impurity_decrease=2e-4,random_state=0).fit(Xm[q],c[r,j][q]))
            s.t[m]=L
        cs=c[o]; 
    def step(s,r,x):
        R=r.numpy(); X=np.concatenate([R>0,R<0],-1).astype(np.float32); g=np.zeros_like(R); xx=x.numpy()
        for m in np.unique(xx):
            k=np.where(xx==m)[0]
            for j,t in enumerate(s.t[m]):
                if t is not None: g[k,j]=(1-(t.predict(X[k])/s.a[j]))/2
        n=-r*(1-2*torch.tensor(g).clamp(0,1)); return torch.where(F.one_hot(SQ_[x-1],64).bool(),-torch.ones_like(n),n)
if __name__=='__main__':
    lab=np.arange(8900,9000); Rd=reader(lab,B); Yt=read(Rd,te); t0=time.time()
    torch.manual_seed(0); R=Rule(); learn(R,B[:N],B[:N],2.); print('told every board: network rules',acc(track(R,None,te)),acc(track(R,Yt,te))[0],flush=True)
    t0=time.time(); Q=Trees(B,B,3000,leaf=15); print('told every board: tree rules',acc(track(Q,None,te)),acc(track(Q,Yt,te))[0],time.time()-t0,flush=True)
    Y=torch.cat([read(Rd,slice(a,a+500)) for a in range(0,N,500)]); a=(Y[:N].abs()*f[:N]).sum((0,1))/f[:N].sum((0,1)); print('attenuation',float(a.mean()))
    R.load_state_dict(torch.load('/tmp/R4.pt')); bel=track(R,Y,slice(0,N)); 
    for leaf in (40,120): Q=Trees(bel,Y,N,leaf=leaf,atten=a.numpy()); print('trees from belief, leaf',leaf,'rules alone',acc(track(Q,None,te)),'belief',acc(track(Q,Yt,te))[0],time.time()-t0,flush=True)
