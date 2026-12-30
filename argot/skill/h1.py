"""Three questions about thoughts as values: can one model's thought be handed to another, does a damaged thought snap back, and what does a blend of two do?"""
import sys, pickle, random, functools; sys.path.insert(0,'../multi'); from score import *; import torch
SEED=int(sys.argv[1]); N=int(sys.argv[2]); r=random.Random(SEED); X={n:pickle.load(open(f'../multi/{f}.pkl','rb')) for n,f in (('codi','r4_codi'),('coconut','r4b_coconut'))}; Ms={n:LM(n) for n in X}; out={}
num={n:{int(X[n].out[z]):z for z in range(X[n].N)} for n in X}
def probs2(n):
    P=[]
    while len(P)<n:
        p=draw(r); 
        if inside(*p): P.append(p)
    return P
for a,b in (('codi','coconut'),('coconut','codi')):
    # sender solves step one; the receiver gets its thought written into a DIFFERENT problem's register and must finish that problem from the sender's number
    P=probs2(N); Q=probs2(N); Q=[(q[0],[q[1][0]]+q[1][1:]) for q in Q]; L,_=Ms[a].go([ptext(p) for p in P],stop=X[a].reg[1][0]); T=L[:,X[a].reg[1][0]]; v=np.array([gold(p[0],p[1][:1]) for p in P]); want=np.array([gold(int(x),q[1][1:]) if inside(int(x),q[1][1:]) else -9 for x,q in zip(v,Q)]); ok=want>0
    st=np.array([X[a].link.get(int(t),-1) for t in Ms[a].show(T)]); nm=[int(X[a].out[z]) if z>=0 else -1 for z in st]; has=np.array([m in num[b] for m in nm]); tx=[ptext(q) for q in Q]
    tr=torch.stack([X[b].rep[num[b][m]] if m in num[b] else torch.zeros(768) for m in nm]); shuffled=tr[torch.randperm(N,generator=torch.Generator().manual_seed(0))]
    own=Ms[b].go([problem(int(x),[sent(i) for i in q[1][1:]]) for x,q in zip(v,Q)])[1]
    f=lambda W:Ms[b].go(tx,{k:W for k in X[b].reg[1]})[1]; e=lambda y:wil((y==want)[ok].sum(),ok.sum())
    y=f(tr); y[~has]=-1; out[f'{a}->{b}']=dict(raw=e(f(T)),raw_rescaled=e(f(T/T.norm(dim=1,keepdim=True)*X[b].rep.norm(dim=1).mean())),translated=e(y),translated_wrong_number=e(f(shuffled)),receiver_reads_text=e(own))
    print(a,b,{k:q['pct'] for k,q in out[f'{a}->{b}'].items()},flush=True)
for n in X:
    M=Ms[n]; reg=X[n].reg[1]; Q=probs2(N); tx=[ptext(q) for q in Q]; vals=[r.choice([x for x in num[n] if 8<=x<=50]) for _ in Q]; want=np.array([gold(x,q[1][1:]) if inside(x,q[1][1:]) else -9 for x,q in zip(vals,Q)]); ok=want>0; W=X[n].rep[[num[n][x] for x in vals]]; g=torch.Generator().manual_seed(SEED); Z=torch.randn(W.shape,generator=g); Z=Z/Z.norm(dim=1,keepdim=True)*W.norm(dim=1,keepdim=True)
    ctr=X[n].rep.mean(0); spread=float((X[n].rep-ctr).norm(dim=1).mean()/X[n].rep.norm(dim=1).mean()); out[n+' spread']=spread
    out[n+' noise']={s:wil((M.go(tx,{k:W+s*Z for k in reg})[1]==want)[ok].sum(),ok.sum()) for s in (0,.1,.2,.3,.5,.75,1.)}; print(n,'spread',round(spread,2),'noise',{s:q['pct'] for s,q in out[n+' noise'].items()},flush=True)
    vb=[r.choice([x for x in num[n] if 8<=x<=50 and abs(x-a)>=6]) for a in vals]; W2=X[n].rep[[num[n][x] for x in vb]]; wb=np.array([gold(x,q[1][1:]) if inside(x,q[1][1:]) else -9 for x,q in zip(vb,Q)]); o2=ok&(wb>0); bl={}
    for t in (0,.25,.4,.5,.6,.75,1.):
        y=M.go(tx,{k:(1-t)*W+t*W2 for k in reg})[1]; lo,hi=np.minimum(want,wb),np.maximum(want,wb); bl[t]=dict(first=round(float((y==want)[o2].mean()),3),second=round(float((y==wb)[o2].mean()),3),between=round(float(((y>lo)&(y<hi))[o2].mean()),3))
    out[n+' blend']=bl; print(n,'blend',bl,flush=True)
json.dump(out,open(sys.argv[3],'w'),indent=1) if (json:=__import__('json')) else 0
