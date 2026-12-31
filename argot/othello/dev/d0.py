import sys,random,time,numpy as np,torch
from board import *; from ogpt import O
rng=random.Random(0); G=[g for g in (game(rng) for _ in range(260)) if g][:200]
T=torch.tensor([[TOK[m] for m in g[0]] for g in G])
for n in ['synthetic_model.pth','championship_model.pth']:
    M=O(n)
    if n[0]=='s': print({k:tuple(v.shape) for k,v in M.p.items() if 'blocks.' not in k or 'blocks.0.' in k})
    t=time.time()
    with torch.no_grad(): P=M.rest(M.upto(T,0),0).softmax(-1)
    ok=tot=top=ex=0; mass=0
    for i,g in enumerate(G):
        for t_ in range(58):
            L={TOK[m] for m in legal(g[2][t_],g[1][t_])}
            top+=int(P[i,t_].argmax()) in L; tot+=1; pr=set(torch.where(P[i,t_]>.01)[0].tolist()); ex+=pr==L; mass+=float(P[i,t_][list(L)].sum())
    print(n,'top move legal',top/tot,'legal set exact at 1%',ex/tot,'mass',mass/tot,'secs',round(time.time()-t,1))
