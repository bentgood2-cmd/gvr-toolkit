import sys,time,numpy as np,torch,warnings; warnings.filterwarnings('ignore')
from cons import *
L=int(sys.argv[1]); z=np.load(f'/tmp/g{L}.npz'); Gr=z['Gr']; H=z['H'][:,4:54]; G,_=games(400,1)
B=np.array([[np.array(b)*p for b,p in zip(g[2],g[1])] for g in G])[:,4:54].reshape(-1,64)
h=H.reshape(-1,512); mu=h.mean(0); h=h-mu; C=h.T@h/len(h); w,U=np.linalg.eigh(C); w=np.maximum(w,1e-6*w.max()); S=(U*np.sqrt(w))@U.T; Si=(U/np.sqrt(w))@U.T
def corr(R,Y):
    v=h@R.T; v=(v-v.mean(0))/(v.std(0)+1e-9); y=(Y-Y.mean(0))/(Y.std(0)+1e-9); return v.T@y/len(y)
def score(R,name,show=False):
    c=np.abs(corr(R,B.astype(float))); e=np.abs(corr(R,(B!=0).astype(float))); b=c.max(0)
    print(f'{name:28s} atoms {len(R):4d}  colour mean {b.mean():.3f} >.8: {(b>.8).sum()} >.6: {(b>.6).sum()} | filled {e.max(0).mean():.3f} >.8: {(e.max(0)>.8).sum()}',flush=True)
    if show: print((b.reshape(8,8)*100).astype(int)); print((e.max(0).reshape(8,8)*100).astype(int))
def ica(X,K,it=120,seed=0,fun='tanh'):
    X=torch.tensor(X,dtype=torch.float32); X=X/X.norm(dim=1,keepdim=True); m=X.mean(0); X=X-m
    e,V=torch.linalg.eigh(X.T@X/len(X)); e,V=e[-K:],V[:,-K:]; Z=X@V/e.sqrt()
    r=torch.Generator().manual_seed(seed); W=torch.linalg.qr(torch.randn(K,K,generator=r))[0]
    for i in range(it):
        Y=Z@W.T
        if fun=='tanh': g=torch.tanh(Y); gp=(1-g*g).mean(0)
        else: ex=torch.exp(-Y*Y/2); g=Y*ex; gp=((1-Y*Y)*ex).mean(0)
        N=g.T@Z/len(Z)-gp[:,None]*W; a,s,b=torch.linalg.svd(N); W2=a@b; d=float((1-(W2*W).sum(1).abs()).max()); W=W2
        if d<1e-4: break
    return ((W*e.sqrt())@V.T).numpy()       # mixing directions: how each part shows up in effects
if __name__=='__main__':
    X=Gr@S
    for n in (38400,len(X)):
        for K in (112,128,160,200):
            t=time.time(); R=ica(X[:n],K)@Si; score(R,f'n{n} K{K} {time.time()-t:.0f}s')
    for f in ('tanh','gauss'): score(ica(X,144,fun=f)@Si,f,True)
