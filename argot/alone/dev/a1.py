"""How rough is the start? Effects of the blurry model, split into 200 directions, against the best a told linear probe can do."""
import numpy as np,torch; from cons import *; from parts import *; L=5
z=np.load('/tmp/dev_big.npz'); T=torch.tensor(z['T'][:3000].astype(int)); B=(z['B']*z['who'][...,None])[:3000,4:54]; M=O('championship_model.pth'); A=Ask(M,L); rng=np.random.default_rng(0); E=[]
H,kv=A.memory(T[:1500])
for _ in range(1200):
    g=torch.tensor(rng.integers(1500,size=256)); t=torch.tensor(rng.integers(4,56,size=256)); x=torch.tensor(rng.integers(1,61,size=256)); h=H[g,t].clone().requires_grad_(); o=A.ask(h,kv,g,t); o=o-o.mean(-1,keepdim=True); d,=torch.autograd.grad(o[torch.arange(256),x].sum(),h); E.append(d.numpy())
kv=None; E=np.concatenate(E); np.save('/tmp/Eb.npy',E)
with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L)[:,4:54] for i in range(0,3000,250)]).reshape(-1,512).numpy()
B=B.reshape(-1,64); n=len(H)//2; mu=H[:n].mean(0); h=H-mu; W=np.linalg.solve(h[:n].T@h[:n]+30*np.eye(512),h[:n].T@(B[:n]-B[:n].mean(0)))
def cor(X,Y): X=(X-X.mean(0))/(X.std(0)+1e-9); Y=(Y-Y.mean(0))/(Y.std(0)+1e-9); return X.T@Y/len(X)
told=np.diag(cor(h[n:]@W,B[n:]*1.)); 
for K in (128,200,300):
    P=Parts(H[:20000],E.copy(),K); c=np.abs(cor((h[n:])@(P.all@P.Si).T,B[n:]*1.)).max(0); f=np.abs(cor((h[n:])@(P.all@P.Si).T,(B[n:]!=0)*1.)).max(0); print(K,'colour best atom mean inner',c.reshape(8,8)[1:7,1:7].mean().round(3),'told',told.reshape(8,8)[1:7,1:7].mean().round(3),'filled',np.nanmean(f).round(3)); 
    if K==200: print((c.reshape(8,8)*100).astype(int)); print((told.reshape(8,8)*100).astype(int))
