import sys,time,numpy as np,torch,warnings; warnings.filterwarnings('ignore')
from cons import *; from sklearn.decomposition import FastICA; from sklearn.linear_model import Ridge
L=int(sys.argv[1]); z=np.load(f'/tmp/g{L}.npz'); Gr=z['Gr']; H=z['H'][:,4:54]; G,_=games(400,1)
B=np.array([[np.array(b)*p for b,p in zip(g[2],g[1])] for g in G])[:,4:54].reshape(-1,64)   # +1 mine -1 yours 0 empty; scoring only
h=H.reshape(-1,512); mu=h.mean(0); h=h-mu; C=h.T@h/len(h); w,U=np.linalg.eigh(C); w=np.maximum(w,1e-6*w.max()); S=(U*np.sqrt(w))@U.T; Si=(U/np.sqrt(w))@U.T
def corr(R,Y):
    v=h@R.T; v=(v-v.mean(0))/(v.std(0)+1e-9); y=(Y-Y.mean(0))/(Y.std(0)+1e-9); return v.T@y/len(y)
def score(R,name):
    c=np.abs(corr(R,B.astype(float))); e=np.abs(corr(R,(B!=0).astype(float)))
    b=c.max(0); print(f'{name:28s} atoms {len(R):4d}  colour: mean best |r| {b.mean():.3f}  tiles>.8: {(b>.8).sum()}  >.6: {(b>.6).sum()} distinct {len(set(c.argmax(0)))} | occupied mean {e.max(0).mean():.3f} >.8: {(e.max(0)>.8).sum()}',flush=True)
def ksvd(X,K,k,it=25,seed=0):
    X=torch.tensor(X,dtype=torch.float32); X=X/X.norm(dim=1,keepdim=True); r=torch.Generator().manual_seed(seed)
    D=X[torch.randperm(len(X),generator=r)[:K]].clone()
    for i in range(it):
        a=X@D.T; idx=a.abs().topk(k,1)[1]; Ds=D[idx]; Gm=Ds@Ds.transpose(1,2)+1e-3*torch.eye(k); co=torch.linalg.solve(Gm,(Ds@X[...,None]))[...,0]
        A=torch.zeros(len(X),K).scatter_(1,idx,co); D=torch.linalg.solve(A.T@A+1e-2*torch.eye(K),A.T@X); n=D.norm(dim=1,keepdim=True)
        dead=(A.abs().sum(0)<1e-6)|(n[:,0]<1e-6); D=D/n.clamp_min(1e-6); D[dead]=X[torch.randperm(len(X),generator=r)[:int(dead.sum())]]
    return D.numpy(),float((X-A@D).pow(2).sum(1).mean())
# ceiling
n=len(h)*3//4; R=np.stack([np.linalg.solve(h[:n].T@h[:n]+50*np.eye(512),h[:n].T@(B[:n,i]-B[:n,i].mean())) for i in range(64)]); score(R,'told the board (ceiling)')
rr=np.random.default_rng(0); score(rr.normal(size=(192,512)),'random directions')
P=np.linalg.svd(h[::5],full_matrices=False)[2]; score(P[:192],'thoughts: PCA')
f=FastICA(128,max_iter=150,random_state=0,whiten='unit-variance').fit(h[::2]); score(f.components_,'thoughts: ICA')
Gw=Gr@S
for K,k in [(128,6),(128,12),(192,8),(192,15)]:
    D,e=ksvd(Gw,K,k); score(D@Si if 0 else D@Si,f'effects(w): sparse {K}/{k} e{e:.2f}')
    D,e=ksvd(Gr,K,k); score(D,f'effects: sparse {K}/{k} e{e:.2f}')
for nm,X,back in [('w',Gw,Si),('raw',Gr,None)]:
    X=X/np.linalg.norm(X,axis=1,keepdims=True); f=FastICA(128,max_iter=200,random_state=0,whiten='unit-variance',fun='logcosh').fit(X); D=f.mixing_.T; score(D@back if back is not None else D,f'effects({nm}): ICA 128')
