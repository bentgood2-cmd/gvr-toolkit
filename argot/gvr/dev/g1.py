import json,time,warnings,pickle; warnings.filterwarnings('ignore'); from check import *; import numpy as np
W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['library','garage','bathroom','bedroom']; R=Checked(LM('/home/claude/qwen15'),k=8); rng=random.Random(4); S=[]; t0=time.time()
for sp in ('dev','test'):
    for k,F in W.FRAMES[sp].items():
        for f in F:
            for _ in range(5): a,b=rng.sample(range(3),2); r=rng.randrange(4); S.append((f.format(A=W.WHO[a],B=W.WHO[b],R=W.ROOM[r]),W.effect(k,a,b,r),k,f,sp))
Q=R.readings([s[0] for s in S]); pickle.dump((S,Q),open('/tmp/g1.pkl','wb')); print(len(S),int(time.time()-t0))
key=lambda e:tuple(sorted((a,tuple(v)) for a,v in e))
for sp in ('dev','test'):
    I=[i for i,s in enumerate(S) if s[4]==sp]; g=lambda f:round(float(np.mean([f(i) for i in I])),3); T={i:key(S[i][1]) for i in I}
    print(sp,'greedy',g(lambda i:Q[i][0][0]==T[i]),'grammar ok',g(lambda i:Q[i][0][1]))
    for K in (3,5,8):
        vote=lambda i,K=K,gr=False:Counter([p for p,o in Q[i][:K] if o or not gr] or [Q[i][0][0]]).most_common(1)[0]
        print('  K',K,'vote',g(lambda i:vote(i)[0]==T[i]),'vote after grammar',g(lambda i:vote(i,gr=True)[0]==T[i]),'any right',g(lambda i:any(p==T[i] for p,_ in Q[i][:K])))
    A={}
    for i in I: v=Counter(p for p,_ in Q[i]).most_common(1)[0]; A.setdefault(v[1],[]).append(v[0]==T[i])
    print('  agreement of 8 -> right',{k:(round(float(np.mean(v)),2),len(v)) for k,v in sorted(A.items())})
