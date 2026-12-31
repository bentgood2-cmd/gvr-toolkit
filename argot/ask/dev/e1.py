"""How well can Argot tell when it is wrong? Old wordings, three draws each, eight renamings, one model."""
import sys,time,pickle,warnings; warnings.filterwarnings('ignore'); from check import *; from book import *
W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['studio','barn','hall','shop']; mp,out=sys.argv[1:3]; R=Checked(LM(mp),k=8); rng=random.Random(18); key=lambda e:tuple(sorted((a,tuple(v)) for a,v in e)); S=[]; t0=time.time()
for sp in ('dev','test','test17'):
    for k,F in W.FRAMES[sp].items():
        for f in F:
            for _ in range(3): a,b=rng.sample(range(3),2); r=rng.randrange(4); S.append((f.format(A=W.WHO[a],B=W.WHO[b],R=W.ROOM[r]),key(W.effect(k,a,b,r)),k,f,sp))
Q=R.readings([s[0] for s in S]); pickle.dump((S,Q),open(out,'wb')); print(out,len(S),'single',np.mean([q[0][0]==s[1] for s,q in zip(S,Q)]).round(3),'vote',np.mean([choose(q)[0]==s[1] for s,q in zip(S,Q)]).round(3),int(time.time()-t0))
