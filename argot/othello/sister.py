"""Round 11b. The part finder of round 11, unchanged (parts.py), on the championship checkpoint with games drawn from its own play. python3 sister.py make|run OUT"""
import sys,json,time,pickle,os,numpy as np,torch; sys.path.insert(0,'dev')
from s0 import own_games; from cons import *; from parts import *; from board import *
M=O('championship_model.pth')
if sys.argv[1]=='make':
    G=own_games(M,2000,7001,1000); pickle.dump(G,open('/tmp/own.pkl','wb')); print(len(G),len({tuple(g[0]) for g in G})); sys.exit()
out=sys.argv[2]; R={}; t0=time.time(); rng=np.random.default_rng(7002); L=5
def say(k,v): R[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(R,open(out,'w'),indent=1,default=float)
G=pickle.load(open('/tmp/own.pkl','rb')); learn,test=G[:1500],G[1500:2000]; tk=lambda G:torch.tensor([[TOK[m] for m in g[0]] for g in G]); T=tk(learn)
def bd(G): return np.array([[np.array(b)*p for b,p in zip(a[2],a[1])] for a in G])[:,4:54].reshape(-1,64)
A=Ask(M,L); H,kv=A.memory(T); E=[]
for lo,hi in ((4,54),(30,56)):
    for _ in range(700):
        g=torch.tensor(rng.integers(1500,size=256)); t=torch.tensor(rng.integers(lo,hi,size=256)); x=torch.tensor(rng.integers(1,61,size=256))
        h=H[g,t].clone().requires_grad_(); o=A.ask(h,kv,g,t); o=o-o.mean(-1,keepdim=True); d,=torch.autograd.grad(o[torch.arange(256),x].sum(),h); E.append(d.numpy())
kv=None; E=np.concatenate(E); h=H[:,4:54].reshape(-1,512).numpy(); H=None; P=Parts(h[:20000],E); E=None; say('parts',len(P.A)); Rd=Reader(P,h); sg=Rd.par>=0; say('signed_parts',int(sg.sum()))
# SCORING
Bl=bd(learn); B=bd(test); t=tk(test); Hs,kvs=A.memory(t); F=Hs[:,4:54].reshape(-1,512).numpy(); V=Rd.val(F); Fi=(B!=0)*1; inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]
def cor(X,Y): X=(X-X.mean(0))/(X.std(0)+1e-9); Y=(Y-Y.mean(0))/(Y.std(0)+1e-9); return X.T@Y/len(X)
mu=h.mean(0); z=h-mu; W=np.linalg.solve(z.T@z+1e-3*np.eye(512)*np.trace(z.T@z)/512,z.T@(Bl-Bl.mean(0))); C=z.T@z/len(z)
told=np.diag(cor((F-mu)@W,B*1.)); say('told_probe_inner_r80',int((told[inner]>.8).sum())); say('told_probe_mean_r_inner',float(told[inner].mean()))
ca=np.abs(cor((F-P.mu)@(P.all@P.Si).T,B*1.)); cf=np.abs(cor((F-P.mu)@(P.all@P.Si).T,Fi*1.)); 
for th in (.8,.6): say(f'colours_r{th}_all200',int((ca.max(0)>th).sum())); say(f'filled_r{th}_all200',int((cf.max(0)>th).sum()))
vb=np.abs(np.nan_to_num(cor(V*1.,np.concatenate([B,Fi],1)*1.))); col=np.zeros(64)
for s in range(64): j=int(vb[:,s].argmax()); x=V[:,j] if sg[j] else 2*V[:,j]; col[s]=max((x==B[:,s]+1).mean(),(2-x==B[:,s]+1).mean())
say('inner_colours_95',int((col[inner]>=.95).sum())); say('inner_colours_90',int((col[inner]>=.9).sum()))
w=np.where(~sg)[0]; fil=[max((V[:,j]==Fi[:,s]).mean(),(1-V[:,j]==Fi[:,s]).mean()) for s in SQ for j in [w[vb[w,64+s].argmax()]]]; say('filled_99',int(sum(np.array(fil)>=.99)))
up=dn=nu=nd=0                                       # does the model USE the board? flip a disc along the told direction, watch moves that become legal or illegal
for _ in range(2000):
    i=int(rng.integers(len(B))); s=int(rng.choice(inner))
    if not B[i,s]: continue
    pl=test[i//50][1][i%50+4]; b=[int(a)*pl for a in B[i]]; b2=b[:]; b2[s]=-b2[s]; a,q=set(legal(b,pl)),set(legal(b2,pl))
    if a==q: continue
    e=torch.tensor((-3*B[i,s]*(C@W[:,s]/(W[:,s]@C@W[:,s])))[None],dtype=torch.float32); g,k=torch.tensor([i//50]),torch.tensor([i%50+4])
    with torch.no_grad(): d=(A.ask(Hs[g,k]+e,kvs,g,k).log_softmax(-1)-A.ask(Hs[g,k],kvs,g,k).log_softmax(-1))[0]
    for m in q-a: nu+=1; up+=float(d[TOK[m]])>1
    for m in a-q: nd+=1; dn+=float(d[TOK[m]])<-1
say('told_flip_newly_legal_rises',up/nu); say('told_flip_newly_illegal_falls',dn/nd); say('done',time.time()-t0)
