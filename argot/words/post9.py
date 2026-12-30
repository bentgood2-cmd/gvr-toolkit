"""After round 9 (exploratory). 1: why was the shuffled control accepted? 2: are the two missing states a matter of sample size?"""
from sw import *; q=lambda*a:0; J={}
w=World(101,(8,5)); M=Model(w,'models/r9_101a.pt'); a=extract(M,960,say=q); b=extract(M,960,shuffle=True,say=q); da=dictionary(a,b); print('shuffled run: same table as the unshuffled run after renaming:',(da[a.D]==b.D[da]).mean()); J['shuffle_same_table']=float((da[a.D]==b.D[da]).mean())
class Detached:
    """A control that does detach meaning: every thought is replaced, wherever it is written, by one with its coordinates in a random order that differs each time."""
    def __init__(s,M): s.M=M; s.NI,s.NQ,s.draw=M.NI,M.NQ,M.draw; s.g=torch.Generator().manual_seed(1)
    def mix(s,V): return torch.stack([v[torch.randperm(len(v),generator=s.g)] for v in V])
    def run(s,P,write=None,stop=None): return s.M.run(P,{k:s.mix(v) for k,v in write.items()} if write else None,stop)
    def probe(s,Q,T): return s.M.probe(Q,s.mix(T))
try: X=extract(Detached(M),960,say=print); t=truth(w,X); J['detached']=f'ACCEPTED {X.N}, cells {t["cells_right"]["pct"]}'
except Abstain as e: J['detached']=f'refused: {e}'
print('detached control',J['detached'],flush=True)
w=World(102,(6,4,3)); M=Model(w,'models/r9_102.pt'); r=random.Random(902); c=Counter(w.trace(p[0],p[1])[0] for p in [w.draw(r) for _ in range(1200)][:900]); print('rarest states in the round 9 sample',sorted((c[s],s) for s in w.states)[:4]); J['rarest']=[[c[s],list(s)] for s in sorted(w.states,key=lambda s:c[s])[:4]]
X=extract(M,902,n_bank=3000,n_state=2700,say=q); t=truth(w,X); J['more_thoughts']={k:v for k,v in t.items()}; print('three times the thoughts',t); json.dump(J,open('post9.json','w'),indent=1,default=float)
