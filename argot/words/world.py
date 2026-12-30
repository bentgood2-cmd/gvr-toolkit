"""Random text worlds with no numbers. A state is a record of named fields. Every world has its own words, map, rules and conditionals. Training and scoring only."""
import random, itertools
PLACES='kitchen hall attic cellar garden library bedroom tower chapel stable'.split(); THINGS='nothing key lamp book cup rope'.split(); MOODS='calm angry sad brave'.split()
class World:
    def __init__(w, seed, sizes=(8,5)):
        r=random.Random(seed); w.seed=seed; w.F=[r.sample(PLACES,sizes[0]),['nothing']+r.sample(THINGS[1:],sizes[1]-1)]+([r.sample(MOODS,sizes[2])] if len(sizes)>2 else []); R,T=w.F[0],w.F[1]; w.names=['room','thing','mood'][:len(sizes)]
        w.I=[]; add=lambda t,f: w.I.append((t,f)); upd=lambda s,i,v: s[:i]+(v,)+s[i+1:]
        for d in 'north south east west up down'.split():
            m={a:b for a,b in zip(r.sample(R,len(R)),r.sample(R,len(R))) if a!=b and r.random()<.6}; add(f'goes {d}',lambda s,m=m: upd(s,0,m.get(s[0],s[0])))
        for x in T[1:]: add(f'takes the {x}',lambda s,x=x: upd(s,1,x))
        add('drops everything',lambda s: upd(s,1,'nothing'))
        k=r.choice(T[1:]); a,b=r.sample(R,2); add('tries the gate',lambda s,k=k,a=a,b=b: upd(s,0,{a:b,b:a}.get(s[0],s[0])) if s[1]==k else s)
        p,q=r.sample(T[1:],2); add('visits the trader',lambda s,p=p,q=q: upd(s,1,{p:q,q:p}.get(s[1],s[1])))
        h=dict(zip(T,[r.choice(R) for _ in T])); add('follows the ghost',lambda s,h=h: upd(s,0,h[s[1]]))            # where the ghost leads depends only on the thing carried
        if len(sizes)>2:
            M=w.F[2]; c=dict(zip(M,M[1:]+M[:1])); add('hears music',lambda s,c=c: upd(s,2,c[s[2]])); add('sleeps',lambda s,M=M: upd(s,2,M[0])); add('meets a rival',lambda s,M=M: upd(upd(s,2,M[1]),1,'nothing') if s[2]==M[2] else upd(s,2,M[2]))
        add('waits',lambda s:s); w.NI=len(w.I); w.states=list(itertools.product(*w.F)); w.NQ=len(sizes)
        w.words=['<pad>','<bot>','<eot>','Ann','is','has','feels','.','?']+w.names+sorted({x for t,_ in w.I for x in t.split()}|{x for f in w.F for x in f}); w.ix={x:i for i,x in enumerate(w.words)}
    def draw(w,r): return r.choice(w.states),tuple(r.randrange(w.NI) for _ in range(3)),r.randrange(w.NQ)
    def text(w,p):
        t=['Ann','is',p[0][0],'has',p[0][1]]+(['feels',p[0][2]] if w.NQ>2 else [])+['.']
        for i in p[1]: t+=['Ann']+w.I[i][0].split()+['.']
        return t+[w.names[p[2]],'?']
    def ids(w,p): return [w.ix[x] for x in w.text(p)]
    def trace(w,s,ops):
        o=[]
        for i in ops: s=w.I[i][1](s); o.append(s)
        return o
    def held(w,p): return (w.states.index(p[0])*7+p[1][0]*17+p[1][1]*31+p[1][2]*71)%10==0            # a tenth of start + sequence combinations is never trained on
