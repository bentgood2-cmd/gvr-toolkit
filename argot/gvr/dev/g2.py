import time,warnings,pickle; warnings.filterwarnings('ignore'); from check import *
W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['library','garage','bathroom','bedroom']; S,Q=pickle.load(open('/tmp/g1.pkl','rb')); R=Checked(LM('/home/claude/qwen15'),k=8); t0=time.time()
mv=R.moved([s[0] for s in S]); pickle.dump(mv,open('/tmp/mv.pkl','wb')); print(int(time.time()-t0)); key=lambda e:tuple(sorted((a,tuple(v)) for a,v in e)); T=[key(s[1]) for s in S]; tr=np.array([[p in [a for a,_ in e] for p in range(3)] for e in T])
for sp in ('dev','test'):
    I=[i for i,s in enumerate(S) if s[4]==sp]; print(sp,'moved? right',((mv>.5)==tr)[I].mean().round(3),{lam:round(float(np.mean([choose(Q[i],mv[i],lam)[0]==T[i] for i in I])),3) for lam in (0,.25,.5,1,2)})
    D={}
    for i in I: D.setdefault(S[i][2],[]).append((choose(Q[i])[0]==T[i],choose(Q[i],mv[i],.5)[0]==T[i]))
    print('  ',{k:np.mean(v,0).round(2).tolist() for k,v in D.items()})
