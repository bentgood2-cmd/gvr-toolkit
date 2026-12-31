"""The pieces of round 13 as a module: thoughts, reader, tree rules, running belief."""
import time,numpy as np,torch; from sklearn.tree import DecisionTreeRegressor as DT; from board import start; from ogpt import O
import torch.nn.functional as F
torch.set_grad_enabled(True); SQ_=torch.tensor([i for i in range(64) if i not in (27,28,35,36)]); S0=torch.tensor(start()).float()
class Data:
    def __init__(s,f): z=np.load(f); s.T=torch.tensor(z['T'].astype(int)); s.who=z['who']; s.abs=z['B']; s.B=torch.tensor(z['B']*z['who'][...,None]).float(); s.f=s.B!=0
def thoughts(M,T,i,L):
    with torch.no_grad(): return torch.cat([M.upto(T[i[a:a+250]],L).half() for a in range(0,len(i),250)])
def reader(h,y,lam=300.):
    h=h.reshape(-1,512).float(); y=y.reshape(-1,64); mu=h.mean(0); h=h-mu; W=torch.zeros(512,64); b=torch.zeros(64)
    for s in range(64): m=y[:,s]!=0; hh=h[m]; b[s]=y[m,s].mean(); W[:,s]=torch.linalg.solve(hh.T@hh+lam*torch.eye(512),hh.T@(y[m,s]-b[s]))
    return lambda q:torch.cat([((a.float()-mu)@W+b).clamp(-.95,.95) for a in q.split(250)])
class Trees:                                       # one small tree per move x slot: is the slot flipped?
    def __init__(s,prev,target,moves,leaf,atten=None):
        P=torch.cat([S0.expand(len(prev),1,64),prev[:,:-1]],1).numpy(); X=np.concatenate([P>0,P<0],-1).astype(np.float32).reshape(-1,128); sg=np.sign(P).reshape(-1,64); c=target.numpy().reshape(-1,64)*-sg; x=moves.numpy().reshape(-1); s.a=np.ones(64) if atten is None else atten; s.t={}
        for m in range(1,61):
            r=np.where(x==m)[0]; Xm=X[r]; s.t[m]=[None if (sg[r,j]!=0).sum()<2*leaf or SQ_[m-1]==j else DT(min_samples_leaf=leaf,min_impurity_decrease=2e-4,random_state=0).fit(Xm[sg[r,j]!=0],c[r,j][sg[r,j]!=0]) for j in range(64)]
    def step(s,r,x):
        Q=r.numpy(); X=np.concatenate([Q>0,Q<0],-1).astype(np.float32); g=np.zeros_like(Q); xx=x.numpy()
        for m in np.unique(xx):
            k=np.where(xx==m)[0]
            for j,t in enumerate(s.t[m]):
                if t is not None: g[k,j]=(1-t.predict(X[k])/s.a[j])/2
        n=-r*(1-2*torch.tensor(g).clamp(0,1)); return torch.where(F.one_hot(SQ_[x-1],64).bool(),-torch.ones_like(n),n)
def track(Q,Y,T,f,trust=.3,keep=.97):                # belief per slot in [-1,1]; Y None: rules alone, from the opening
    r=S0.expand(len(T),64).clone(); o=torch.zeros(len(T),59,64)
    for k in range(59):
        x=T[:,k]; q=(Q.step(r,x)*keep).clamp(-.999,.999)
        if Y is not None: q=torch.tanh(torch.atanh(q)+trust*torch.atanh(Y[:,k])); q=torch.where(F.one_hot(SQ_[x-1],64).bool(),-torch.ones_like(q),q)
        r=q*f[:,k]; o[:,k]=r
    return o

def self_taught(D,M,lab,un,L=4,leaves=(80,60),say=print):
    """a rough reader from a few true games, then two rounds of Argot learning rules from its own belief: the model's rules, as far as Argot can tell"""
    rd=reader(thoughts(M,D.T,lab,L),D.B[lab]); Yu=rd(thoughts(M,D.T,un,L)); Ql=Trees(D.B[lab],D.B[lab],D.T[lab],5); fu=D.f[un]; bel=track(Ql,Yu,D.T[un],fu)
    for k,leaf in enumerate(leaves):
        att=((Yu*torch.sign(bel)*fu).sum((0,1))/fu.sum((0,1))).clamp(.15,1).numpy(); Qs=Trees(bel,Yu,D.T[un],leaf,att); say('learned',k)
        if k<len(leaves)-1: bel=track(Qs,Yu,D.T[un],fu)
    return rd,Ql,Qs
