"""Round 13. python3 r13.py GAMES.npz OUT DEVGAMES.npz. Can a blurry model's language clean itself up? What does it learn if it cannot?"""
import sys,json,time,os,numpy as np,torch; from sklearn.tree import DecisionTreeRegressor as DT; from board import start; from ogpt import O
import torch.nn.functional as F
z=np.load(sys.argv[1]); out=sys.argv[2]; T=torch.tensor(z['T'].astype(int)); B=torch.tensor(z['B']*z['who'][...,None]).float(); NU=8500; t0=time.time(); R={}
def say(k,v): R[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(R,open(out,'w'),indent=1,default=float)
seen={a.tobytes() for a in z['T'][:9500]}|{a.tobytes() for a in np.load(sys.argv[3])['T']}; te=np.array([i for i in range(9500,10000) if z['T'][i].tobytes() not in seen]); say('test_games',len(te))
f=B!=0; SQ_=torch.tensor([i for i in range(64) if i not in (27,28,35,36)]); S0=torch.tensor(start()).float(); M=O('championship_model.pth'); un=np.arange(NU); lab100=np.arange(9400,9500); second=np.arange(8500,9000)
def thoughts(i,L):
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
def track(Q,Y,i,trust=.3,keep=.97):                # belief per slot in [-1,1]; Y None: rules alone, from the opening
    r=S0.expand(len(i),64).clone(); o=torch.zeros(len(i),59,64)
    for k in range(59):
        x=T[i,k]; q=(Q.step(r,x)*keep).clamp(-.999,.999)
        if Y is not None: q=torch.tanh(torch.atanh(q)+trust*torch.atanh(Y[:,k])); q=torch.where(F.one_hot(SQ_[x-1],64).bool(),-torch.ones_like(q),q)
        r=q*f[i,k]; o[:,k]=r
    return o
w=slice(4,54); b=B[te][:,w]; op=b!=0
def share(A,C,mk): return float((torch.sign(A)==torch.sign(C))[mk].float().mean())
Ht,Hl=thoughts(te,4),thoughts(lab100,4); rd=reader(Hl,B[lab100]); Yt=rd(Ht); Yu=rd(thoughts(un,4)); say('reader_100',share(Yt[:,w],b,op))
Ql=Trees(B[lab100],B[lab100],T[lab100],5); Lr=track(Ql,None,te)[:,w]; Lb=track(Ql,Yt,te)[:,w]; say('label_rules',share(Lr,b,op)); say('label_belief',share(Lb,b,op))
bel=track(Ql,Yu,un); fu=f[un]
for k,leaf in enumerate((80,60)):
    att=((Yu*torch.sign(bel)*fu).sum((0,1))/fu.sum((0,1))).clamp(.15,1).numpy(); Qs=Trees(bel,Yu,T[un],leaf,att); Sr=track(Qs,None,te)[:,w]; Sb=track(Qs,Yt,te)[:,w]; say(f'self_rules_{k+1}',share(Sr,b,op)); say(f'self_belief_{k+1}',share(Sb,b,op))
    if k==0: bel=track(Qs,Yu,un)
# a second reading of the model, never used above: other depth, other labelled games
V=reader(thoughts(second,6),B[second])(thoughts(te,6))[:,w]; say('second_reading',share(V,b,op)); wr=op&(torch.sign(V)!=b); ri=op&(torch.sign(V)==b)
for nm,A in (('self',Sr),('label',Lr)): say(f'{nm}_agrees_with_model',share(A,V,op)); say(f'{nm}_same_mistake',share(A,V,wr)); say(f'{nm}_wrong_where_model_right',1-share(A,b,ri))
g=np.random.default_rng(0); n=len(te); D=[]
sm=[((torch.sign(A)==torch.sign(V))&wr).sum((1,2)).numpy() for A in (Sr,Lr)]; wn=wr.sum((1,2)).numpy()
for _ in range(2000): i=g.integers(n,size=n); D.append((sm[0][i].sum()-sm[1][i].sum())/wn[i].sum())
say('same_mistake_gap_ci',[float(np.quantile(D,q)) for q in (.025,.975)])
say('told_every_board_rules',share(track(Trees(B[un[:4000]],B[un[:4000]],T[un[:4000]],15),None,te)[:,w],b,op))
for m in (300,1000):
    l=np.arange(9500-m,9500); q=Trees(B[l],B[l],T[l],5); r_=reader(thoughts(l,4),B[l]); y=r_(Ht); say(f'curve_{m}',dict(reader=share(y[:,w],b,op),rules=share(track(q,None,te)[:,w],b,op),belief=share(track(q,y,te)[:,w],b,op)))
say('done',time.time()-t0)
