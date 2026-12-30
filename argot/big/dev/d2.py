from big import *; w=Big(0); A=Agent(w,'models/d0.pt'); g=np.random.default_rng(1); ix={t:i for i,(t,_) in enumerate(w.I)}; n=1500; print('gate rooms',w.gate,'home',w.home)
for fill in (0,1,2,3,5):
    for up in (0,1):
        S=w.starts(n,g); S[:,0]=g.choice(w.gate,n); O=[np.full(n,ix['pulls the lever' if up else 'waits'])]
        F=[i for i,(t,e) in enumerate(w.I) if t!='pulls the lever']; O+= [g.choice(F,n) for _ in range(fill)]; O.append(np.full(n,ix['tries the gate'])); O=np.stack(O,1); T=true_after(w,S,O[:,:-1]); m=np.isin(T[:,0],w.gate); T2=w.step(T,O[:,-1]); a=A.answers(A.go(A.start(S),O),[0])[:,0]; print('filler steps',fill,'lever up' if up else 'lever down','right at the gate',(a==w.tok[0,T2[:,0]])[m].mean().round(3),m.sum())
