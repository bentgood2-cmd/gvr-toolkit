"""Scoring in the 48,000-state worlds. Truth is used here only."""
import sys, json, math, time; from xf import *; from agent import *; from sim import rules_right
def wil(k,n,z=1.96):
    k,n=int(k),int(n); p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return dict(k=k,n=n,pct=round(100*p,2),lo=round(100*(c-h)/d,2),hi=round(100*(c+h)/d,2))
def true_after(w,S,O):
    for k in range(O.shape[1]): S=w.step(S,O[:,k])
    return S
tokens=lambda w,S: np.stack([w.tok[f,S[:,f]] for f in range(6)],1)
def to_tok(X,Z): inv=[{v:t for t,v in d.items()} for d in X.L.val]; return np.stack([np.array([inv[f].get(int(z),-1) for z in Z[:,f]]) for f in range(6)],1)
def learn(w,A,seed,say=print): X=Learner(A,seed,say=say).learn(); words(X,A); return X
def read_test(w,A,X,g,n=4000,k=5):
    S=w.starts(n,g); O=g.integers(0,w.NI,(n,k)); a=A.answers(A.go(A.start(S),O)); t=tokens(w,true_after(w,S,O)); Z=read_start(X,A.text(S).numpy())
    for j in range(k): Z=step(X,Z,O[:,j])
    p=to_tok(X,Z); m=n*6; return dict(steps=k,agent_right=wil((a==t).sum(),m),language_right=wil((p==t).sum(),m),predicts_agent=wil((p==a).sum(),m),agent_all_six=wil((a==t).all(1).sum(),n),language_all_six=wil((p==t).all(1).sum(),n))
def shorten_test(w,A,X,g,n=300,k=40):
    S=w.starts(n,g); O=g.integers(0,w.NI,(n,k)); t=tokens(w,true_after(w,S,O)); a=A.answers(A.go(A.start(S),O)); Q=[shorten(X,o,range(6)) for o in O]; b=np.stack([A.answers(A.go(A.start(S[i:i+1]),np.array([q],int).reshape(1,-1)))[0] for i,q in enumerate(Q)])
    R=w.starts(60,g); R[:,6]=g.integers(0,2,60); eq=[(true_after(w,R,np.tile(o,(60,1)))[:,:6]==true_after(w,R,np.tile(np.array(q,int),(60,1)))[:,:6]).all() for o,q in zip(O,Q)]
    return dict(length=k,shortened_length=round(float(np.mean([len(q) for q in Q])),2),same_meaning=wil(sum(eq),n),agent_as_written=wil((a==t).all(1).sum(),n),agent_shortened=wil((b==t).all(1).sum(),n))
def goal_test(w,A,X,P,g,n=200):
    """Goal: all six visible parts. The planner sees the opening sentence and the goal, never the agent's reply."""
    S,G=w.starts(n,g),w.starts(n,g); Z=read_start(X,A.text(S).numpy()); v=A.start(S); ok=rnd=0; ln=[]; none=0
    for i in range(n):
        goal={f:X.L.val[f].get(int(w.tok[f,G[i,f]]),-1) for f in range(6)}; p=P.plan(Z[i],goal) if -1 not in goal.values() and (Z[i]>=0).all() else None
        if p is None: none+=1; continue
        ln.append(len(p)); run=lambda q: A.answers(A.go(v[i:i+1],np.array([q],int).reshape(1,-1)))[0]; want=w.tok[np.arange(6),G[i,:6]]; ok+=(run(p)==want).all(); rnd+=(run(g.integers(0,w.NI,len(p)))==want).all()
    return dict(goals=n,no_plan=none,reached=wil(ok,n),mean_length=round(float(np.mean(ln)),2),random_programs_of_the_same_length=wil(rnd,n))
def handoff_test(w,A,XA,B,XB,PB,g,n=200,k=4):
    """A lives through an opening and six instructions. Its state must continue in B, which gets either A's raw thought or a program, written in B's language, that recreates A's state from a fixed opening."""
    S=w.starts(n,g); O=g.integers(0,w.NI,(n,6)); lev=[i for i,(t,_) in enumerate(w.I) if t=='pulls the lever'][0]; O[g.random(n)<.5,0]=lev; gate=[i for i,(t,_) in enumerate(w.I) if t=='tries the gate'][0]; R=g.integers(0,w.NI,(n,k)); t=tokens(w,true_after(w,true_after(w,S,O),R)); va=A.go(A.start(S),O); ans=A.answers(va); exp=[A.answers(A.go(va,np.tile(o,(n,1))),[q])[:,0] for o,q in XA.L.tests]
    S0=np.tile(w.starts(1,g),(n,1)); vb=B.start(S0); z0=read_start(XB,B.text(S0[:1]).numpy())[0]; inv=[{v:t_ for t_,v in d.items()} for d in XB.L.val]; out=[]; none=0; ln=[]
    for i in range(n):
        goal={f:XB.L.val[f].get(int(ans[i,f]),-1) for f in range(6)}; best=None
        for h in itertools.product(*[range(XB.size[f]) for f in range(6,XB.nf)]):              # unseen parts: keep the setting under which B's language agrees with A's experiments
            s=np.array([[goal[f] for f in range(6)]+list(h)]); good=0
            for (o,q),e in zip(XA.L.tests,exp):
                y=s
                for j in o: y=step(XB,y,np.array([j]))
                good+=inv[q].get(int(y[0,q]),-1)==e[i]
            if best is None or good>best[0]: best=(good,h)
        for f,x in zip(range(6,XB.nf),best[1]): goal[f]=x
        p=PB.plan(z0,goal) if -1 not in goal.values() else None; none+=p is None; p=p or []; ln.append(len(p)); out.append(B.go(vb[i:i+1],np.array([p],int).reshape(1,-1)))
    f=lambda v: wil((B.answers(B.go(v,R))==t).sum(),n*6); al=lambda v: wil((B.answers(B.go(v,R))==t).all(1).sum(),n); vt=torch.cat(out); own=wil((A.answers(A.go(va,R))==t).all(1).sum(),n)
    return dict(raw=f(va),translated=f(vt),nothing=f(vb),raw_all_six=al(va),translated_all_six=al(vt),nothing_all_six=al(vb),A_itself_all_six=own,no_program=none,mean_program=round(float(np.mean(ln)),2))
def full(w,A,ls,ts,say=print):
    t=time.time(); X=learn(w,A,ls,say); ok,n,bad=rules_right(w,X); g=np.random.default_rng(ts); J=dict(states=w.nstates,thoughts=X.L.n,slip=X.L.slip,parts=X.size,true_parts=[len(f) for f in w.F]+[2],experiments=[dict(do=[w.I[i][0] for i in o],ask=w.names[q]) for o,q in X.L.tests],rules=dict(right=wil(ok,n),wrong=bad),learn_seconds=round(time.time()-t))
    J['read']=read_test(w,A,X,g); J['shorten']=shorten_test(w,A,X,g); P=Planner(X); J['goals']=goal_test(w,A,X,P,g); return X,P,J
def show(o,p=''):
    for k,v in o.items():
        if isinstance(v,dict) and 'pct' in v: print(p,k,v['pct'],f"({v['k']}/{v['n']})")
        elif isinstance(v,dict): print(p,k); show(v,p+'  ')
        else: print(p,k,v)
