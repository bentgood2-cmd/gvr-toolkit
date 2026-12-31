import time,random,sys; from read import *; from collections import defaultdict
M=LM('/home/claude/qwen15'); R=Reader(M); rng=random.Random(1); t0=time.time(); S=[W.sentence(rng,'dev') for _ in range(130)]
P=R.moves([s[0] for s in S]); D=defaultdict(list); bad=Counter()
for (t,e,k,f),(p,g) in zip(S,P): ok=sorted(p)==sorted(e); D[k].append(ok); 
for (t,e,k,f),(p,g) in zip(S,P):
    if sorted(p)!=sorted(e): bad[f,W.write(e).replace(t,''),g.strip()]+=1
print('sentence read right',np.mean([sorted(p)==sorted(e) for (t,e,k,f),(p,g) in zip(S,P)]).round(3),{k:round(float(np.mean(v)),2) for k,v in D.items()},int(time.time()-t0)); [print('  ',b) for b in list(bad)[:14]]
st=[tuple(rng.sample(range(4),3)) for _ in S]; n=R.update(st,[s[0] for s in S]); D=defaultdict(list); [D[s[2]].append(a==W.run(b,s[1])) for a,b,s in zip(n,st,S)]; print('own notes: state right after one sentence',np.mean(sum(D.values(),[])).round(3),{k:round(float(np.mean(v)),2) for k,v in D.items()},int(time.time()-t0))
