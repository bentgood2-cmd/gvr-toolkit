"""A small latent reasoner trained from scratch, Coconut style: written steps are replaced one at a time by thoughts that are fed back in."""
import sys, time, torch, torch.nn as nn, torch.nn.functional as F, random, numpy as np; from world import *
torch.set_num_threads(2); NT=3; PAD=40
class Blk(nn.Module):
    def __init__(s,d,h): super().__init__(); s.h=h; s.a=nn.LayerNorm(d); s.b=nn.LayerNorm(d); s.q=nn.Linear(d,3*d); s.o=nn.Linear(d,d); s.m=nn.Sequential(nn.Linear(d,4*d),nn.GELU(),nn.Linear(4*d,d))
    def forward(s,x,mk):
        B,T,D=x.shape; q,k,v=s.q(s.a(x)).view(B,T,3,s.h,D//s.h).permute(2,0,3,1,4); x=x+s.o(F.scaled_dot_product_attention(q,k,v,attn_mask=mk).transpose(1,2).reshape(B,T,D)); return x+s.m(s.b(x))
class Net(nn.Module):
    def __init__(s,V,d=160,L=4,h=5): super().__init__(); s.t=nn.Embedding(V,d); s.p=nn.Embedding(64,d); s.b=nn.ModuleList(Blk(d,h) for _ in range(L)); s.n=nn.LayerNorm(d); s.u=nn.Linear(d,V,bias=False); s.apply(lambda m: nn.init.normal_(m.weight,0,.02) if isinstance(m,(nn.Linear,nn.Embedding)) else None)
    def h(s,e,mk,pos):
        T=e.shape[1]; A=torch.ones(T,T,dtype=torch.bool).tril()[None,None]&mk[:,None,None,:].bool()|torch.eye(T,dtype=torch.bool)[None,None]; x=e+s.p(pos)
        for b in s.b: x=b(x,A)
        return s.n(x)
def pack(w,P):
    I=[w.ids(p)+[w.ix['<bot>']] for p in P]; n=max(map(len,I)); return torch.tensor([[0]*(n-len(i))+i for i in I]),torch.tensor([[0]*(n-len(i))+[1]*len(i) for i in I])
class Model:
    def __init__(s,w,path=None):
        s.w=w; s.NI,s.NQ=w.NI,w.NQ; s.net=Net(len(w.words)); s.draw=w.draw
        if path: s.net.load_state_dict(torch.load(path)); s.net.eval()
    def grow(s,e,mk,v): return torch.cat([e,v],1),torch.cat([mk,mk.new_ones(len(mk),v.shape[1])],1)
    @torch.no_grad()
    def run(s,P,write=None,stop=None,bs=1024):
        """thoughts (n, 3, d) and answer tokens. write: {slot: vectors}. A thought is the vector fed back in at that step."""
        A,H=[],[]
        for b in range(0,len(P),bs):
            x,mk=pack(s.w,P[b:b+bs]); e=s.net.t(x); L=[]
            for k in range(NT):
                h=write[k][b:b+bs] if write and k in write else s.net.h(e,mk,mk.cumsum(1)*mk)[:,-1]; L.append(h)
                if stop==k: break
                e,mk=s.grow(e,mk,h[:,None])
            H.append(torch.stack(L,1))
            if stop is None: e,mk=s.grow(e,mk,s.net.t(torch.full((len(e),1),s.w.ix['<eot>']))); A.append(s.net.u(s.net.h(e,mk,mk.cumsum(1)*mk)[:,-1]).argmax(-1))
        return torch.cat(H),(torch.cat(A).numpy() if A else None)
    def probe(s,Q,T): return s.run([q for _ in range(len(T)) for q in Q],{0:T.repeat_interleave(len(Q),0)})[1].reshape(len(T),len(Q))
    def acc(s,P): return float((s.run(P)[1]==np.array([s.w.ix[s.w.trace(p[0],p[1])[-1][p[2]]] for p in P])).mean())
def train(w,seed,out,sched=(700,400,400,1500),B=128,log=print):
    torch.manual_seed(seed); r=random.Random(seed); M=Model(w); m=M.net; t0=time.time(); opt=torch.optim.AdamW(m.parameters(),lr=1e-3,weight_decay=.01,fused=True)
    def draw(ho,rr=r):
        while 1:
            p=w.draw(rr)
            if w.held(p)==ho: return p
    ev=[draw(True,random.Random(9)) for _ in range(1)]; rr=random.Random(9); ev=[draw(True,rr) for _ in range(1000)]
    for k,n in enumerate(sched):
        for i in range(n):
            for g in opt.param_groups: g['lr']=(1e-3 if k==0 else 6e-4)*min(1,(i+1)/100)*max(.03,min(1,(n-i)/(n*.5)))
            P=[draw(False) for _ in range(B)]; x,mk=pack(w,P); e=m.t(x)
            for _ in range(k): e,mk=M.grow(e,mk,m.h(e,mk,mk.cumsum(1)*mk)[:,-1:])
            t=torch.tensor([[w.ix[v] for s in w.trace(p[0],p[1])[k:] for v in s]+[w.ix['<eot>'],w.ix[w.trace(p[0],p[1])[-1][p[2]]]] for p in P]); z=t.shape[1]; e,mk=M.grow(e,mk,m.t(t)); h=m.h(e,mk,mk.cumsum(1)*mk)[:,-z-1:-1]
            L=F.cross_entropy(m.u(h).reshape(-1,len(w.words)),t.reshape(-1)); opt.zero_grad(); L.backward(); nn.utils.clip_grad_norm_(m.parameters(),1.); opt.step()
            if i%500==0 or i==n-1: log('stage',k,i,round(L.item(),4),round(M.acc(ev),3) if k==3 else '',round(time.time()-t0),flush=True)
    torch.save(m.state_dict(),out); log('DONE held-out',M.acc(ev)); return M
if __name__=='__main__': train(World(int(sys.argv[1]),tuple(map(int,sys.argv[2].split(',')))),int(sys.argv[3]),sys.argv[4])
