from d3 import *
from board import *
M=O(); A_=Ask(M,L); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); Hh,kv=A_.memory(T); from board import *
W=np.linalg.solve(h.T@h,h.T@B); rng=np.random.default_rng(0); res=np.zeros((64,3))
for s in range(64):
    ok=np.where(B[:,s]!=0)[0]; i=rng.choice(ok,128); g=torch.tensor(i//50); t=torch.tensor(i%50+4); y=B[i,s]
    Cw=(h.T@(B[:,s]))/((h@W[:,s])**2).sum(); hh=Hh[g,t]; 
    e=torch.tensor(-2*y[:,None]*(C@W[:,s]/(W[:,s]@C@W[:,s]))[None],dtype=torch.float32)
    with torch.no_grad(): p0=A_.ask(hh,kv,g,t).softmax(-1)>.01; p1=A_.ask(hh+e,kv,g,t).softmax(-1)>.01
    ch=ex=both=0
    for k in range(128):
        b=[int(v)*G[g[k]][1][t[k]] for v in B[i[k]]]; p=G[g[k]][1][t[k]]; b2=b[:]; b2[s]=-b2[s]
        a={TOK[m] for m in legal(b,p)}; q={TOK[m] for m in legal(b2,p)}; m0=set(torch.where(p0[k])[0].tolist()); m1=set(torch.where(p1[k])[0].tolist())
        ch+=a!=q; ex+=(m1==q) if a!=q else 0
    res[s]=ch/128,ex/max(ch,1),0
print('how often flipping a disc changes the legal moves (%)'); print((res[:,0].reshape(8,8)*100).astype(int)); print('told-board flip gives exactly the right new moves (%)'); print((res[:,1].reshape(8,8)*100).astype(int))
