"""A memory-only agent for the bigger worlds: one vector, updated in place by each sentence. Graded on answers to one random question at a time; the switch is never asked about."""
import sys,time; sys.path.insert(0,'../words'); import torch, torch.nn as nn, torch.nn.functional as F, numpy as np, random; from tiny import Net; from bigworld import *
torch.set_num_threads(2)
class Agent:
    def __init__(s,w,path=None,d=160):
        s.w=w; s.net=Net(len(w.words),d); I=[['Ann']+t.split()+['.'] for t,_ in w.I]; n=max(map(len,I)); s.sen=torch.tensor([[0]*(n-len(i))+[w.ix[x] for x in i] for i in I]); s.que=torch.tensor([[w.ix[n+'?']] for n in w.names]); s.T=torch.tensor(w.tok); s.pre=torch.tensor([w.ix['Ann'],w.ix['is']]); s.dot=torch.tensor([w.ix['.']]); s.NI,s.NQ=w.NI,w.NQ
        if path: s.net.load_state_dict(torch.load(path)); s.net.eval()
    def seg(s,v,x):
        """Memory first, then the words of one sentence; every position sees every other. The output at the memory position is the new memory."""
        m=s.net; v=s.net.t.weight[1].expand(len(x),-1) if v is None else v; e=torch.cat([v[:,None],m.t(x)],1)+m.p(torch.arange(x.shape[1]+1)); mk=torch.cat([torch.ones(len(x),1,dtype=torch.bool),x>0],1)[:,None,None]
        for b in m.b: e=b(e,mk)
        return m.n(e[:,0])
    def text(s,S): n=len(S); return torch.cat([s.pre.expand(n,-1)]+[s.T[f][torch.as_tensor(S[:,f])][:,None] for f in range(6)]+[s.dot.expand(n,-1)],1)
    def begin(s,S): return s.seg(None,s.text(S))
    def step(s,v,i): return s.seg(v,s.sen[torch.as_tensor(i)])
    def ask(s,v,q): return s.net.u(s.seg(v,s.que[torch.as_tensor(q)]))
    @torch.no_grad()
    def go(s,v,ops,bs=16384):
        """Apply instruction columns ops (n, k) to thoughts v."""
        return torch.cat([s._go(v[b:b+bs],ops[b:b+bs]) for b in range(0,len(v),bs)])
    def _go(s,v,o):
        for k in range(o.shape[1]): v=s.step(v,o[:,k])
        return v
    @torch.no_grad()
    def answers(s,v,qs=None,bs=16384):
        """Answer tokens to every question (n, NQ)."""
        qs=range(s.NQ) if qs is None else qs; return np.stack([torch.cat([s.ask(v[b:b+bs],np.full(len(v[b:b+bs]),q)).argmax(-1) for b in range(0,len(v),bs)]).numpy() for q in qs],1)
    @torch.no_grad()
    def start(s,S,bs=16384): return torch.cat([s.begin(S[b:b+bs]) for b in range(0,len(S),bs)])
def train(w,seed,out,steps=3000,B=256,T=5,d=160,log=print,init=None,lr=1e-3):
    torch.manual_seed(seed); g=np.random.default_rng(seed+1000*(init is not None)); A=Agent(w,init,d=d); A.net.train(); m=A.net; opt=torch.optim.AdamW(m.parameters(),lr=1e-3,weight_decay=.01,fused=True); t0=time.time(); ge=np.random.default_rng(9)
    for i in range(steps):
        for q in opt.param_groups: q['lr']=lr*min(1,(i+1)/200)*max(.02,min(1,(steps-i)/(steps*.6)))
        S=w.starts(B,g); v=A.begin(S); VV,YY=[v],[S]
        for k in range(T): o=g.integers(0,w.NI,B); lev=[x for x,(t,_) in enumerate(w.I) if t in('pulls the lever','tries the gate')]; z=g.random(B)<.15; o[z]=g.choice(lev,z.sum()); z=np.isin(S[:,0],w.gate)&(g.random(B)<.3); o[z]=lev[1]; v=A.step(v,o); S=w.step(S,o); VV.append(v); YY.append(S)
        x=torch.cat(VV); Y=np.concatenate(YY); q=g.integers(0,6,len(x)); y=torch.tensor(w.tok[q,Y[np.arange(len(Y)),q]]); L=F.cross_entropy(A.ask(x,q),y); opt.zero_grad(); L.backward(); nn.utils.clip_grad_norm_(m.parameters(),1.); opt.step()
        if i%500==0 or i==steps-1: log('step',i,round(L.item(),4),'5-step acc',round(acc(A,w,ge,1000,5),4),round(time.time()-t0),flush=True)
        if i%500==499: torch.save(m.state_dict(),out)
    torch.save(m.state_dict(),out); return A
def acc(A,w,g,n,k):
    S=w.starts(n,g); O=g.integers(0,w.NI,(n,k)); a=A.answers(A.go(A.start(S),O))
    for j in range(k): S=w.step(S,O[:,j])
    return float((a==np.stack([w.tok[f,S[:,f]] for f in range(6)],1)).mean())
def grow(w,seed,out,a=2500,b=2000):
    """Short stretches first, then long ones, so that things mentioned long ago are still remembered."""
    train(w,seed,out,a,T=5); return train(w,seed,out,b,B=192,T=12,init=out,lr=5e-4)
def switch_memory(A,w,fill=5,n=2000,seed=1):
    """Does the agent still know, some sentences later, that the lever was pulled?"""
    g=np.random.default_rng(seed); ix={t:i for i,(t,_) in enumerate(w.I)}; S=w.starts(n,g); F=[i for i,(t,_) in enumerate(w.I) if t!='pulls the lever']; O=np.stack([np.full(n,ix['pulls the lever'])]+[g.choice(F,n) for _ in range(fill)]+[np.full(n,ix['tries the gate'])],1); T=S
    for k in range(fill+1): T=w.step(T,O[:,k])
    m=np.isin(T[:,0],w.gate); T=w.step(T,O[:,-1]); return float((A.answers(A.go(A.start(S),O),[0])[:,0]==w.tok[0,T[:,0]])[m].mean())
if __name__=='__main__': grow(Big(int(sys.argv[1])),int(sys.argv[2]),sys.argv[3])
