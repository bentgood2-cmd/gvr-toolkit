"""Sister model: does it play legally on games it would play itself? Moves are drawn from its own distribution among legal moves."""
import sys; sys.path.insert(0,'..'); import random,time,numpy as np,torch
from board import *; from ogpt import O
def own_games(M,n,seed,batch=500):
    """Games sampled from the model's own next-move distribution, legal moves only (first move: uniform). Only full-length games are kept."""
    gen=np.random.default_rng(seed); out=[]
    while len(out)<n:
        S=[(start(),1,[],[],[]) for _ in range(batch)]; dead=[False]*batch
        for k in range(59):
            if k:
                T=torch.tensor([[TOK[m] for m in s[2]] for s in S])
                with torch.no_grad(): P=M.rest(M.upto(T,0),0)[:,-1].softmax(-1).numpy()
            for i,(b,p,mv,who,bs) in enumerate(S):
                L=legal(b,p)
                if dead[i] or not L: dead[i]=True; mv.append(mv[-1] if mv else 19); continue
                w=np.array([P[i,TOK[m]] for m in L]) if k else np.ones(len(L)); w=w/w.sum(); m=L[gen.choice(len(L),p=w)]
                b=play(b,m,p); p=-p; mv.append(m)
                if not legal(b,p) and legal(b,-p): p=-p
                who.append(p); bs.append(b); S[i]=(b,p,mv,who,bs)
        out+=[(s[2],s[3],s[4]) for s,d in zip(S,dead) if not d]
    return out[:n]
if __name__=='__main__':
    M=O('championship_model.pth'); t=time.time(); G=own_games(M,200,1,400); print('secs',time.time()-t)
    T=torch.tensor([[TOK[m] for m in g[0]] for g in G])
    with torch.no_grad(): P=M.rest(M.upto(T,0),0).softmax(-1)
    for lo,hi in ((0,15),(15,30),(30,45),(45,58)):
        top=[];mass=[]
        for i,g in enumerate(G):
            for k in range(lo,hi): L=[TOK[m] for m in legal(g[2][k],g[1][k])]; top.append(int(P[i,k].argmax()) in L); mass.append(float(P[i,k][L].sum()))
        print(lo,hi,'favourite legal',np.mean(top),'mass on legal',np.mean(mass))
