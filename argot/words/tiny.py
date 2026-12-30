"""An agent whose only memory is its thought. It reads one sentence at a time with the previous thought in front of it, then the sentence is gone.
Training grades answers only: nothing says what a thought should contain, that it has parts, or how to write them down."""
import sys, time, torch, torch.nn as nn, torch.nn.functional as F, random, numpy as np; from world import *
torch.set_num_threads(2); NT=3; PAD=40
class Blk(nn.Module):
    def __init__(s,d,h): super().__init__(); s.h=h; s.a=nn.LayerNorm(d); s.b=nn.LayerNorm(d); s.q=nn.Linear(d,3*d); s.o=nn.Linear(d,d); s.m=nn.Sequential(nn.Linear(d,4*d),nn.GELU(),nn.Linear(4*d,d))
    def forward(s,x,mk):
        B,T,D=x.shape; q,k,v=s.q(s.a(x)).view(B,T,3,s.h,D//s.h).permute(2,0,3,1,4); x=x+s.o(F.scaled_dot_product_attention(q,k,v,attn_mask=mk).transpose(1,2).reshape(B,T,D)); return x+s.m(s.b(x))
class Net(nn.Module):
    def __init__(s,V,d=128,L=2,h=4): super().__init__(); s.t=nn.Embedding(V,d); s.p=nn.Embedding(64,d); s.b=nn.ModuleList(Blk(d,h) for _ in range(L)); s.n=nn.LayerNorm(d); s.u=nn.Linear(d,V,bias=False); s.apply(lambda m: nn.init.normal_(m.weight,0,.02) if isinstance(m,(nn.Linear,nn.Embedding)) else None)
    def h(s,e,mk,pos):
        T=e.shape[1]; A=torch.ones(T,T,dtype=torch.bool).tril()[None,None]&mk[:,None,None,:].bool()|torch.eye(T,dtype=torch.bool)[None,None]; x=e+s.p(pos)
        for b in s.b: x=b(x,A)
        return s.n(x)
class Model:
    def __init__(s,w,path=None,d=128):
        s.w=w; s.NI,s.NQ=w.NI,w.NQ; s.net=Net(len(w.words),d); s.draw=w.draw; s.null=0
        I=[['Ann']+t.split()+['.'] for t,_ in w.I]; n=max(map(len,I)); s.sen=torch.tensor([[0]*(n-len(i))+[w.ix[x] for x in i] for i in I]); s.sid={x:i for i,x in enumerate(w.states)}
        s.beg=torch.tensor([[w.ix[x] for x in ['Ann','is',q[0],'has',q[1]]+(['feels',q[2]] if w.NQ>2 else [])+['.']] for q in w.states]); s.que=torch.tensor([[w.ix[x],w.ix['?']] for x in w.names])
        if path: s.net.load_state_dict(torch.load(path)); s.net.eval()
    def seg(s,v,x):
        """One reading step: previous thought, then the tokens of one sentence. The output at the last token is the new thought."""
        e=s.net.t(x) if v is None else torch.cat([v[:,None],s.net.t(x)],1); mk=torch.ones(e.shape[:2],dtype=torch.long)
        if v is not None: mk[:,1:]=(x>0).long()
        return s.net.h(e,mk,torch.arange(e.shape[1])[None].expand(len(e),-1))[:,-1]
    def begin(s,S): return s.seg(None,s.beg[S])
    def step(s,v,i): return s.seg(v,s.sen[i])
    def ask(s,v,q): return s.net.u(s.seg(v,s.que[q]))
    @torch.no_grad()
    def run(s,P,write=None,stop=None,bs=4096):
        """P: (start, instructions of equal length, question). thoughts[k] = thought after instruction k. write replaces it."""
        A,H=[],[]
        for b in range(0,len(P),bs):
            p=P[b:b+bs]; v=s.begin(torch.tensor([s.sid[x[0]] for x in p])); O=torch.tensor([x[1] for x in p]).reshape(len(p),-1); L=[]
            for k in range(O.shape[1]):
                v=write[k][b:b+bs] if write and k in write else s.step(v,O[:,k]); L.append(v)
                if stop==k: break
            H.append(torch.stack(L,1) if L else v[:,None])
            if stop is None: A.append(s.ask(v,torch.tensor([x[2] for x in p])).argmax(-1))
        return torch.cat(H),(torch.cat(A).numpy() if A else None)
    @torch.no_grad()
    def probe(s,Q,T,bs=8192):
        """Answers for every (thought, ending) pair. Shared work is done once: endings with the same second sentence, then the same third."""
        o=np.zeros((len(T),len(Q)),int); I=torch.tensor([q[1][1:] for q in Q]); qs=torch.tensor([q[2] for q in Q]); n=len(Q)
        for b in range(0,len(T),max(1,bs//n)):
            t=T[b:b+max(1,bs//n)]; m=len(t); v=t.repeat_interleave(n,0)
            for k in range(I.shape[1]): v=s.step(v,I[:,k].repeat(m))
            o[b:b+m]=s.ask(v,qs.repeat(m)).argmax(-1).reshape(m,n).numpy()
        return o
    def acc(s,P): return float((s.run(P)[1]==np.array([s.w.ix[(s.w.trace(p[0],p[1]) or [p[0]])[-1][p[2]]] for p in P])).mean())
def train(w,seed,out,steps=6000,B=256,T=4,d=128,log=print):
    torch.manual_seed(seed); g=np.random.RandomState(seed); M=Model(w,d=d); m=M.net; t0=time.time(); opt=torch.optim.AdamW(m.parameters(),lr=1e-3,weight_decay=.01,fused=True)
    nx=np.array([[M.sid[f(s)] for _,f in w.I] for s in w.states]); an=torch.tensor([[w.ix[x] for x in s] for s in w.states]); rr=random.Random(9); ev=[]
    while len(ev)<1000:
        p=w.draw(rr)
        if w.held(p): ev.append(p)
    H=np.array([[[[w.held((s,(i,j,k),0)) for k in range(w.NI)] for j in range(w.NI)] for i in range(w.NI)] for s in w.states]) if w.NI**3*len(w.states)<2e6 else None
    for i in range(steps):
        for q in opt.param_groups: q['lr']=1e-3*min(1,(i+1)/200)*max(.02,min(1,(steps-i)/(steps*.6)))
        S=g.randint(0,len(w.states),B); O=g.randint(0,w.NI,(B,T))
        if H is not None: bad=H[S,O[:,0],O[:,1],O[:,2]]; keep=~bad; S,O=S[keep],O[keep]                # held-out three-step openings are never trained on
        v=M.begin(torch.tensor(S)); VV=[]; YY=[]
        for k in range(T+1):
            if k: v=M.step(v,torch.tensor(O[:,k-1])); S=nx[S,O[:,k-1]]
            VV.append(v); YY.append(an[S])
        V=torch.cat(VV); Y=torch.cat(YY); q=torch.tensor(g.randint(0,w.NQ,len(V))); L=F.cross_entropy(M.ask(V,q),Y[torch.arange(len(V)),q]); opt.zero_grad(); L.backward(); nn.utils.clip_grad_norm_(m.parameters(),1.); opt.step()
        if i%1000==0 or i==steps-1: log('step',i,round(L.item(),4),'held-out',round(M.acc(ev),3),round(time.time()-t0),flush=True)
    torch.save(m.state_dict(),out); return M
if __name__=='__main__': train(World(int(sys.argv[1]),tuple(map(int,sys.argv[2].split(',')))),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]) if len(sys.argv)>5 else 6000)
