import sys,time,numpy as np,torch; from invent import *; from ogpt import O; from board import SQ
z=np.load('/tmp/dev_big.npz'); T=torch.tensor(z['T'].astype(int)); B=torch.tensor((z['B']*z['who'][...,None])[...,SQ]).float(); M=O('championship_model.pth'); L0=4; torch.set_grad_enabled(True)
N=7000; te=slice(9500,10000)
import os
if not os.path.exists('/tmp/H4.npy'):
    X=np.lib.format.open_memmap('/tmp/H4.npy','w+',np.float16,(10000,59,512))
    with torch.no_grad():
        for i in range(0,10000,250): X[i:i+250]=M.upto(T[i:i+250],L0).numpy()
H=np.load('/tmp/H4.npy',mmap_mode='r'); f=B!=0
def reader(idx,Y,lam=300.):
    """one linear reader per slot, on positions where the slot is open; Y in [-1,1]"""
    idx=np.asarray(idx); h=torch.tensor(np.asarray(H[np.sort(idx)],dtype=np.float32)).reshape(-1,512); y=Y[np.sort(idx)].reshape(-1,60); o=f[np.sort(idx)].reshape(-1,60); mu=h.mean(0); h=h-mu; W=torch.zeros(512,60); b=torch.zeros(60)
    for s in range(60):
        m=o[:,s]; hh=h[m]; b[s]=y[m,s].mean(); W[:,s]=torch.linalg.solve(hh.T@hh+lam*torch.eye(512),hh.T@(y[m,s]-b[s]))
    return mu,W,b
def read(R,idx): 
    mu,W,b=R; return (((torch.tensor(np.asarray(H[idx],dtype=np.float32))-mu)@W)+b).clamp(-1,1)
def acc(S): g=torch.sign(S)==B[te]; return round(float(g[f[te]].float().mean()),4),[round(float(g[:,a:a+10][f[te][:,a:a+10]].float().mean()),3) for a in range(4,54,10)]
def fit(L,Y,idx,mins,lr=2e-3,bs=128):
    opt=torch.optim.Adam(L.parameters(),lr); t0=time.time(); it=0; idx=torch.as_tensor(idx)
    while time.time()-t0<mins*60:
        for q in opt.param_groups: q['lr']=lr*min(1,2*(1-(time.time()-t0)/mins/60)+.02)
        i=idx[torch.randint(0,len(idx),(bs,))]; K=59 if it>150 else 20; r=torch.cat([torch.zeros(bs,60),torch.tanh(L.e)[None].expand(bs,-1)],1); l=0; prev=None
        for k in range(K):
            x=T[i,k]; g=L.flipp(r,x); r=-r*(1-2*g); r=torch.where(F.one_hot(x-1,L.n).bool(),-torch.ones_like(r),r); l=l-(Y[i,k]*r[:,:60]*f[i,k]).sum()/ (f[i,k].sum()+1)
        l=l/K; opt.zero_grad(); l.backward(); torch.nn.utils.clip_grad_norm_(L.parameters(),1.); opt.step(); it+=1
    return it
def lang(L,idx):
    with torch.no_grad(): return torch.cat([L(T[idx][a:a+250])[0][...,:60] for a in range(0,len(T[idx]),250)])
if __name__=='__main__':
    for n in [int(a) for a in sys.argv[2:]]:
        lab=np.arange(9000-n,9000); R=reader(lab,B); print('labelled games',n,'reader',acc(read(R,te)),flush=True); torch.manual_seed(0); L=Lang(hid=768,hq=8)
        for rd in range(3):
            Y=torch.cat([read(R,slice(a,a+500)) for a in range(0,N,500)]+[torch.zeros(10000-N,59,60)]); it=fit(L,Y,np.arange(N),float(sys.argv[1])); S=lang(L,te); print('  round',rd,it,'rules',acc(S),flush=True)
            Y=torch.cat([lang(L,slice(0,N)),torch.zeros(10000-N,59,60)]); R=reader(np.arange(0,N,4),torch.sign(Y)); print('          reader',acc(read(R,te)),flush=True)
