import sys; L=int(sys.argv[1]); from d5 import *; from parts import Parts; from board import *
zl=np.load(f'/tmp/late{L}.npz'); hh=H.reshape(-1,512)
for nm,E in (('early+late',np.concatenate([Gr,zl['Gr']])),('late',zl['Gr'])):
    for K in (144,200):
        P=Parts(hh,E,K); s=np.sort(P.snap); print(nm,K,'cut',round(P.cut,3),'parts',len(P.A)); score(P.R,'  ')
P=Parts(hh,np.concatenate([Gr,zl['Gr']]),200)
cb=np.abs(corr(P.R,B*1.)); ce=np.abs(corr(P.R,(B!=0)*1.)); M=O(); A_=Ask(M,L); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); Hh,kv=A_.memory(T)
rng=np.random.default_rng(1)
def edit(sq,dir_,n=96):
    ok=np.where(B[:,sq]!=0)[0]; i=rng.choice(ok,n); g=torch.tensor(i//50); t=torch.tensor(i%50+4); e=dir_(i).astype(np.float32)
    with torch.no_grad(): p0=A_.ask(Hh[g,t],kv,g,t).softmax(-1)>.01; p1=A_.ask(Hh[g,t]+torch.tensor(e),kv,g,t).softmax(-1)>.01
    a=b=c=0
    for k in range(n):
        pl=G[g[k]][1][t[k]]; bd=[int(v)*pl for v in B[i[k]]]; b2=bd[:]; b2[sq]=-b2[sq]; q0={TOK[m] for m in legal(bd,pl)}; q={TOK[m] for m in legal(b2,pl)}; m1=set(torch.where(p1[k])[0].tolist())
        if q0!=q: a+=1; b+=m1==q; c+=len(m1&q)/len(m1|q)
    return b,a,c
inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]
Wt=np.linalg.solve(h.T@h,h.T@B)
def flip(j,sc,alone):
    def f(i):
        v=P.read(hh[i])[:,j]; lo,hi=P.c[j,0],P.c[j,2]; return P.write(j,(np.where(v>(lo+hi)/2,lo,hi)-v)*1.0+ (sc-1)*np.where(v>(lo+hi)/2,lo-hi,hi-lo),alone)
    return f
for sc in (1,1.5):
  for al in (True,False):
    r=np.array([edit(s,flip(cb[:,s].argmax(),sc,al)) for s in inner]); print('Argot flip: strength',sc,'others held' if al else 'alone','exact',(r[:,0].sum()/r[:,1].sum()).round(3),'overlap',(r[:,2].sum()/r[:,1].sum()).round(3))
C_=C
for sc in (1,1.5,2):
    r=np.array([edit(s,lambda i:-2*sc*B[i,s][:,None]*(C_@Wt[:,s]/(Wt[:,s]@C_@Wt[:,s]))[None]) for s in inner]); print('told-board flip',sc,'exact',(r[:,0].sum()/r[:,1].sum()).round(3),'overlap',(r[:,2].sum()/r[:,1].sum()).round(3))
r=np.array([edit(s,lambda i:np.zeros((len(i),512))) for s in inner]); print('no edit exact',(r[:,0].sum()/r[:,1].sum()).round(3),'overlap',(r[:,2].sum()/r[:,1].sum()).round(3))
