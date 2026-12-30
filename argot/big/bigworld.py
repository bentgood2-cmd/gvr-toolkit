"""Random worlds with six visible fields and one hidden switch: 48,000 states. Training and scoring only."""
import random, itertools, numpy as np
V=dict(room='kitchen hall attic cellar garden library bedroom tower chapel stable barn office'.split(),thing='nothing key lamp book cup rope coin'.split(),hat='bare crown hood cap helmet veil'.split(),mood='calm angry sad brave merry'.split(),sky='sunny rainy foggy windy snowy'.split(),friend='nobody Bob Eve Max Zoe Tom'.split())
SIZE=dict(room=10,thing=6,hat=5,mood=4,sky=4,friend=5)
class Big:
    def __init__(w,seed):
        r=random.Random(seed); w.seed=seed; w.names=list(SIZE); w.F=[]
        for n in w.names: k=V[n]; keep=[k[0]] if n in('thing','hat','friend') else []; rest=[x for x in k if x not in keep]; w.F.append(keep+r.sample(rest,SIZE[n]-len(keep)))
        R,T,H,M,S,B=w.F; ix=[{x:i for i,x in enumerate(f)} for f in w.F]; w.NQ=6; w.I=[]; ident=lambda n: np.arange(n)
        # an instruction = list of (field written, fields read, table). Field 6 is the hidden switch.
        add=lambda t,*e: w.I.append((t,list(e))); const=lambda f,v: (f,(),np.array(v))
        def pmap(n,p):
            m=np.arange(n); a,b=r.sample(range(n),n),r.sample(range(n),n)
            for x,y in zip(a,b):
                if r.random()<p: m[x]=y
            return m
        for d in 'north south east west up down'.split(): add(f'goes {d}',(0,(0,),pmap(10,.6)))
        home=r.randrange(10); add('goes home',const(0,home))
        for i in range(1,6): add(f'takes the {T[i]}',const(1,i))
        add('drops everything',const(1,0))
        for i in range(1,5): add(f'wears the {H[i]}',const(2,i))
        add('bares her head',const(2,0)); add('hears music',(3,(3,),np.roll(np.arange(4),-1))); add('sleeps',const(3,r.randrange(4))); add('waits a day',(4,(4,),np.roll(np.arange(4),-1))); add('prays',const(4,r.randrange(4)))
        for i in range(1,5): add(f'calls {B[i]}',const(5,i))
        add('says goodbye',const(5,0)); add('pulls the lever',(6,(6,),np.array([1,0])))
        g=r.sample([x for x in range(10)],2); t=np.stack([np.arange(10)]*2,1); t[g[0],1],t[g[1],1]=g[1],g[0]; add('tries the gate',(0,(0,6),t))
        f=r.randrange(1,5); p,q=r.sample(range(1,6),2); t=np.stack([np.arange(6)]*5,1); t[p,f],t[q,f]=q,p; add('visits the trader',(1,(1,5),t))
        add('follows the ghost',(0,(1,),np.array([r.randrange(10) for _ in range(6)]))); s=r.randrange(4); t=np.stack([np.arange(5)]*4,1); t[:,s]=0; add('meets the storm',(2,(2,4),t)); add('sings',(3,(5,),np.array([r.randrange(4) for _ in range(5)])))
        add('visits the oracle',(3,(3,),pmap(4,.7)),(5,(5,),pmap(5,.7))); add('waits'); w.NI=len(w.I); w.gate=g; w.home=home
        w.words=['<pad>','<bot>','<eot>','Ann','is','has','feels','.','?',',']+[n+'?' for n in w.names]+sorted({x for t,_ in w.I for x in t.split()}|{x for f in w.F for x in f}); w.ix={x:i for i,x in enumerate(w.words)}; w.tok=np.array([[w.ix[x] for x in f]+[0]*(10-len(f)) for f in w.F])
        w.nstates=2*int(np.prod([len(f) for f in w.F]))
    def step(w,S,i):
        """S: (n,7) field values. i: (n,) instructions. All writes of one instruction read the old state."""
        o=S.copy()
        for k in np.unique(i):
            m=i==k
            for f,ps,t in w.I[k][1]: o[m,f]=t[tuple(S[m][:,p] for p in ps)] if ps else t
        return o
    def starts(w,n,g): return np.concatenate([np.stack([g.integers(0,len(f),n) for f in w.F],1),np.zeros((n,1),int)],1)
