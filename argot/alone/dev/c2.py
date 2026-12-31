import sys,time,numpy as np,torch,torch.nn as nn,torch.nn.functional as F; from board import start
z=np.load('/tmp/dev_big.npz'); T=torch.tensor(z['T'].astype(int)); B=torch.tensor(z['B']*z['who'][...,None]).float(); f=B!=0; H=np.load('/tmp/H4.npy',mmap_mode='r'); N=6000; te=slice(9500,10000); SQ_=torch.tensor([i for i in range(64) if i not in (27,28,35,36)]); S0=torch.tensor(start()).float()
class Rule(nn.Module):
    def __init__(s,hid=1280): super().__init__(); s.a=nn.Linear(128,hid); s.g=nn.Embedding(61,hid); s.m=nn.Embedding(61,hid); s.b=nn.Linear(hid,64); s.d=nn.Embedding(61,64); nn.init.ones_(s.g.weight); nn.init.normal_(s.m.weight,std=.1); nn.init.constant_(s.b.bias,-2.5); nn.init.zeros_(s.d.weight)
    def flip(s,r,x): return torch.sigmoid(s.b(F.relu(s.a(torch.cat([r.clamp(min=0),(-r).clamp(min=0)],-1))*s.g(x)+s.m(x)))+s.d(x))
    def step(s,r,x): n=-r*(1-2*s.flip(r,x)); return torch.where(F.one_hot(SQ_[x-1],64).bool(),-torch.ones_like(n),n)
def reader(idx,Y,lam=300.,w=None):
    h=torch.tensor(np.asarray(H[np.sort(idx)],dtype=np.float32)).reshape(-1,512); y=Y[np.sort(idx)].reshape(-1,64); o=f[np.sort(idx)].reshape(-1,64); mu=h.mean(0); h=h-mu; W=torch.zeros(512,64); b=torch.zeros(64); Cv=torch.zeros(64)
    for s in range(64):
        m=o[:,s]; hh=h[m]; b[s]=y[m,s].mean(); W[:,s]=torch.linalg.solve(hh.T@hh+lam*torch.eye(512),hh.T@(y[m,s]-b[s]))
    return mu,W,b
def read(R,idx): mu,W,b=R; return (((torch.tensor(np.asarray(H[idx],dtype=np.float32))-mu)@W)+b).clamp(-.95,.95)
def acc(S,i=te): g=torch.sign(S)==B[i]; return round(float(g[f[i]].float().mean()),4),[round(float(g[:,a:a+10][f[i][:,a:a+10]].float().mean()),3) for a in range(4,54,10)]
def track(R,Y,i,trust=.3,keep=.97):
    """belief as one number in [-1,1] per slot; Y None -> rules alone"""
    with torch.no_grad():
        n=len(T[i]); r=S0.expand(n,64)*-1; r=S0.expand(n,64).clone(); out=torch.zeros(n,59,64)
        for k in range(59):
            q=(R.step(r,T[i][:,k])*keep).clamp(-.999,.999)
            if Y is not None: q=torch.tanh(torch.atanh(q)+trust*torch.atanh(Y[:,k])); q=torch.where(F.one_hot(SQ_[T[i][:,k]-1],64).bool(),-torch.ones_like(q),q)
            q=q*f[i][:,k]; out[:,k]=q; r=q.clamp(-1,1)
    return out
def learn(R,prev,nxt,mins,lr=2e-3):
    """one move at a time: from the belief before it to the belief after it"""
    opt=torch.optim.Adam(R.parameters(),lr); t0=time.time(); n=len(prev)
    while time.time()-t0<mins*60:
        for q in opt.param_groups: q['lr']=lr*(1.02-(time.time()-t0)/mins/60)
        i=torch.randint(0,n,(2048,)); k=torch.randint(0,59,(2048,)); r=torch.where((k==0)[:,None],S0.expand(2048,64),prev[i,k-1]); y=nxt[i,k]; p=(1+R.step(r,T[i,k])*.98)/2; o=f[i,k]; l=F.binary_cross_entropy(p.clamp(.005,.995)[o],((1+y)/2)[o]); opt.zero_grad(); l.backward(); opt.step()
    return float(l)
if __name__=='__main__':
    n=int(sys.argv[1]); lab=np.arange(9000-n,9000); Rd=reader(lab,B); Y=torch.cat([read(Rd,slice(a,a+500)) for a in range(0,N,500)]); Yt=read(Rd,te); print('labelled',n,'reader',acc(Yt),flush=True); torch.manual_seed(0); R=Rule(); bel=Y*f[:N]
    for rd in range(int(sys.argv[2])):
        l=learn(R,bel,bel if rd else Y*f[:N],float(sys.argv[3])); print(' round',rd,'loss',round(l,3),'rules alone',acc(track(R,None,te))[0],'belief',acc(track(R,Yt,te)),flush=True)
        bel=track(R,Y,slice(0,N)); Rd=reader(np.arange(0,N,4),bel); Y=torch.cat([read(Rd,slice(a,a+500)) for a in range(0,N,500)]); Yt=read(Rd,te); print('   reader',acc(Yt)[0],'belief with it',acc(track(R,Yt,te))[0],flush=True)
