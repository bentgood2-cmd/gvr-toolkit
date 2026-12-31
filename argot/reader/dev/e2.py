import time,random,sys,warnings; warnings.filterwarnings('ignore'); from read import *
M=LM('/home/claude/qwen15'); R=Reader(M); rng=random.Random(2); t0=time.time()
S=[W.sentence(rng,'dev') for _ in range(60)]; P=R.moves([s[0] for s in S]); print('read',np.mean([sorted(p)==sorted(s[1]) for s,(p,g) in zip(S,P)]),int(time.time()-t0))
op=lambda st:' '.join(f'{W.WHO[i]} is in the {W.ROOM[r]}.' for i,r in enumerate(st)); q=lambda p:f'\nQuestion: Where is {W.WHO[p]} now?\nAnswer: {W.WHO[p]} is in the'
for n in (1,3,5,8):
    X=[(tuple(rng.sample(range(4),3)),[W.sentence(rng,'dev') for _ in range(n)]) for _ in range(40)]; T=[];A=[]; 
    pm=R.moves([s[0] for _,ss in X for s in ss]); 
    for m,(st,ss) in enumerate(X):
        t=a=st
        for k,s in enumerate(ss): t=W.run(t,s[1]); a=W.run(a,pm[m*n+k][0])
        T.append(t);A.append(a)
    N=[st for st,_ in X]
    for k in range(n): N=R.update(N,[ss[k][0] for _,ss in X])
    pl=M.ask([op(st)+' '+' '.join(s[0] for s in ss)+q(p) for st,ss in X for p in range(3)]).argmax(1).reshape(-1,3); T=np.array(T); print(n,'model alone',(pl==T).mean().round(3),'own notes',(np.array(N)==T).mean().round(3),'Argot',(np.array(A)==T).mean().round(3),'nobody ever moved',(np.array([st for st,_ in X])==T).mean().round(3),int(time.time()-t0),flush=True)
