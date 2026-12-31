import time,warnings,pickle; warnings.filterwarnings('ignore'); from check import *
W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['library','garage','bathroom','bedroom']; S,Q=pickle.load(open('/tmp/g1.pkl','rb')); R=Checked(LM('/home/claude/qwen15'),k=8); t0=time.time(); key=lambda e:tuple(sorted((a,tuple(v)) for a,v in e))
rng=random.Random(8); pool=[]; seen=set()
F=[(k,f) for k,v in W.FRAMES['dev'].items() for f in v]; rng.shuffle(F)
for k,f in F: a,b=rng.sample(range(3),2); r=rng.randrange(4); pool.append((f.format(A=W.WHO[a],B=W.WHO[b],R=W.ROOM[r]),key(W.effect(k,a,b,r))))
new=R.teach([t for t,_ in pool]); d=dict(pool); print('taught itself',len(new),'right',np.mean([key(e)==d[t] for t,e in new]),int(time.time()-t0)); [print('  ',t,'=>',W.write(e)) for t,e in new]
I=[i for i,s in enumerate(S) if s[4]=='test']; X=R.readings([S[i][0] for i in I]); T=[key(S[i][1]) for i in I]; print('before: greedy',np.mean([Q[i][0][0]==t for i,t in zip(I,T)]).round(3),'vote',np.mean([choose(Q[i])[0]==t for i,t in zip(I,T)]).round(3),'| after teaching itself: greedy',np.mean([x[0][0]==t for x,t in zip(X,T)]).round(3),'vote',np.mean([choose(x)[0]==t for x,t in zip(X,T)]).round(3),'both votes',np.mean([choose(x+Q[i])[0]==t for x,i,t in zip(X,I,T)]).round(3),int(time.time()-t0))
D={}; [D.setdefault(S[i][2],[]).append(choose(x)[0]==t) for x,i,t in zip(X,I,T)]; print({k:round(float(np.mean(v)),2) for k,v in D.items()}); pickle.dump((I,X),open('/tmp/g3.pkl','wb'))
