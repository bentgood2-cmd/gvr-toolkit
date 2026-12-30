"""Scoring for word worlds. The true rules are used here and nowhere in xw.py."""
import sys, math, json, pickle; from xw import *; from tiny import *
def wil(k,n,z=1.96):
    k,n=int(k),int(n); p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return dict(k=k,n=n,pct=round(100*p,2),lo=round(100*(c-h)/d,2),hi=round(100*(c+h)/d,2))
def truth(w,X):
    """Match found states to true records by what they answer, then compare tables."""
    rec=[tuple(w.words[t] for t in row) for row in X.out]; ok=[s in w.states for s in rec]; good=n=0
    for z,s in enumerate(rec):
        for i in range(w.NI):
            n+=1; good+=ok[z] and rec[X.D[z,i]]==w.trace(s,(i,))[0]
    return dict(true_states=len(w.states),found=X.N,distinct=len(set(rec)),real_records=sum(ok),cells_right=wil(good,n))
def true_sig(w):
    S=[]
    for t,f in w.I:
        row=[]
        for q in range(w.NQ):
            v=[(s,f(s)[q]) for s in w.states]
            if all(a[q]==b for a,b in v): row.append('keeps')
            elif len({b for _,b in v})==1: row.append('sets')
            elif all(len({b for a,b in v if a[q]==x})==1 for x in w.F[q]): row.append('maps')
            else: row.append('depends on the other')
        S.append(row)
    return S
def held(w,n,seed):
    r=random.Random(seed); o=[]
    while len(o)<n:
        p=w.draw(r)
        if w.held(p): o.append(p)
    return o
def full(w,M,seed,tseed,n=4000,say=print):
    X=extract(M,seed,say=say); J=dict(moved=X.moved,stray=X.stray,reader=X.reader_ok,same_state_in_second_thought=X.cross,entry=X.entry_ok,truth=truth(w,X)); P=held(w,n,tseed); a=M.run(P)[1]; g=np.array([w.ix[w.trace(p[0],p[1])[-1][p[2]]] for p in P]); q=predict(X,P); bad=a!=g
    perm=np.random.RandomState(0).permutation(X.N); D=X.D; X.D=perm[D]; qs=predict(X,P); X.D=D; J['read']=dict(model_right=wil((a==g).sum(),n),language_right=wil((q==g).sum(),n),predicts_model=wil((q==a).sum(),n),scrambled=wil((qs==a).sum(),n),same_wrong=[int((q[bad]==a[bad]).sum()),int(bad.sum())])
    Fd,R=fields(X); J['record']=R; S,TS=signature(X,Fd),true_sig(w); J['signature_right']=wil(sum(a==b for x,y in zip(S,TS) for a,b in zip(x,y)),len(S)*w.NQ); J['signature']={w.I[i][0]:[S[i],TS[i]] for i in range(w.NI)}
    return X,J
def write_test(w,M,X,seed,n=300,lens=(5,20,60)):
    O=Optimiser(X.D); r=random.Random(seed); J={}
    for ln in lens:
        P=[(r.choice(w.states),tuple(r.randrange(w.NI) for _ in range(ln)),r.randrange(w.NQ)) for _ in range(n)]; g=np.array([w.ix[w.trace(p[0],p[1])[-1][p[2]]] for p in P]); a=M.run(P)[1]; c=[O(p[1]) for p in P]; b=np.array([M.run([(p[0],q,p[2])])[1][0] for p,q in zip(P,c)])
        same=np.mean([all(w.trace(s,p[1])[-1]==(w.trace(s,q) or [s])[-1] for s in w.states) for p,q in zip(P,c)]); J[ln]=dict(as_written=wil((a==g).sum(),n),compiled=wil((b==g).sum(),n),compiled_length=round(float(np.mean([len(q) for q in c])),2),truly_equivalent=round(float(same),3),table_only=wil((predict(X,P)==g).sum(),n))
    return J
def handoff(w,MA,XA,MB,XB,seed,n=1000):
    """A reads the start and first sentence; its thought goes to B, which reads the rest and answers."""
    r=random.Random(seed); P=[w.draw(r) for _ in range(n)]; Q=[w.draw(r) for _ in range(n)]; g=np.array([w.ix[w.trace(p[0],p[1])[-1][p[2]]] for p in P]); T=MA.run(P,stop=0)[0][:,0]; m=dictionary(XA,XB)[XA.by_effect(T)]; ok=m>=0
    # B is given a different beginning, so only the thought can carry the right answer
    R=[(q[0],(q[1][0],)+p[1][1:],p[2]) for p,q in zip(P,Q)]; e=lambda V: wil((MB.run(R,{0:V})[1]==g).sum(),n); V=XB.rep[np.maximum(m,0)]; no=wil((MB.run(R)[1]==g).sum(),n)
    return dict(raw=e(T),translated=e(V),wrong_state=e(V[torch.randperm(n,generator=torch.Generator().manual_seed(0))]),nothing_passed=no,states_translated=wil(ok.sum(),n))
