"""Round 17. python3 r17.py OUT SPLIT SEED [MODEL]. The GVR loop on every translation: generate under renamings, verify by agreement, repair by teaching itself from readings that pass."""
import sys,json,time,warnings; warnings.filterwarnings('ignore'); from check import *
out,split,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]); mp=(sys.argv+['/home/claude/qwen15'])[4]; pools=['dev'] if split=='test' else ['dev','test']
if split!='test17': W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['library','garage','bathroom','bedroom']
else: W.WHO[:]=['Lucy','Mark','Nina']; W.ROOM[:]=['studio','barn','hall','shop']; W.PR=['she','he','she']
M=LM(mp); R0=Checked(M,k=8); R1=Checked(M,k=8,seed=1); rng=random.Random(seed); Z={}; t0=time.time(); key=lambda e:tuple(sorted((a,tuple(v)) for a,v in e)); new=lambda:tuple(rng.sample(range(4),3))
def say(k,v): Z[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(Z,open(out,'w'),indent=1,default=float)
F=[(k,f) for q in pools for k,v in W.FRAMES[q].items() for f in v]; rng.shuffle(F); pool=[]
for k,f in F: a,b=rng.sample(range(3),2); r=rng.randrange(4); pool.append((f.format(A=W.WHO[a],B=W.WHO[b],R=W.ROOM[r]),key(W.effect(k,a,b,r))))
got=R1.teach([t for t,_ in pool]); d=dict(pool); say('taught_itself',dict(from_unlabelled=len(pool),kept=len(got),right=np.mean([key(e)==d[t] for t,e in got]))); say('taught_examples',[[t,W.write(e)] for t,e in got])
def loop(sents):
    A,B=R0.readings(sents),R1.readings(sents); return [dict(single=a[0][0],rename=choose(a)[0],loop=choose(a+b)[0],agree=choose(a+b)[1]) for a,b in zip(A,B)]
S=[]
for k,Fr in W.FRAMES[split].items():
    for f in Fr:
        for _ in range(6): a,b=rng.sample(range(3),2); r=rng.randrange(4); S.append((f.format(A=W.WHO[a],B=W.WHO[b],R=W.ROOM[r]),key(W.effect(k,a,b,r)),k,f))
Q=loop([s[0] for s in S]); H={k:np.array([q[k]==s[1] for q,s in zip(Q,S)]) for k in ('single','rename','loop')}; say('sentence_read_right',{k:v.mean() for k,v in H.items()})
wid={f:i for i,f in enumerate(dict.fromkeys(s[3] for s in S))}; fr=np.array([wid[s[3]] for s in S]); u=np.unique(fr); g=np.random.default_rng(0); say('loop_gain_ci_over_wordings',[float(np.quantile([np.concatenate([(H['loop']*1.-H['single'])[fr==x] for x in g.choice(u,len(u))]).mean() for _ in range(2000)],q)) for q in (.025,.975)])
say('by_kind',{k:{m:round(float(v[[i for i,s in enumerate(S) if s[2]==k]].mean()),3) for m,v in H.items()} for k in W.FRAMES[split]}); ag=np.array([q['agree'] for q in Q]); say('right_by_agreement',{n:(float(H['loop'][m].mean()),int(m.sum())) for n,m in (('90% or more',ag>=.9),('60 to 90%',(ag>=.6)&(ag<.9)),('under 60%',ag<.6)) if m.any()}); say('by_wording',{s[3]:float(H['loop'][fr==wid[s[3]]].mean()) for s in S})
op=lambda st:' '.join(f'{W.WHO[i]} is in the {W.ROOM[r]}.' for i,r in enumerate(st)); ask=lambda B:M.ask([b+f'\nQuestion: Where is {W.WHO[p]} now?\nAnswer: {W.WHO[p]} is in the' for b in B for p in range(3)]).argmax(1).reshape(-1,3)
for n in (5,8):
    X=[(new(),[W.sentence(rng,split) for _ in range(n)]) for _ in range(60)]; q=loop([s[0] for _,ss in X for s in ss]); V={k:[] for k in ('single','rename','loop')}; T=[]
    for m,(st,ss) in enumerate(X):
        t=st; c={k:st for k in V}
        for k,s in enumerate(ss): t=W.run(t,s[1]); c={h:W.run(v,q[m*n+k][h]) for h,v in c.items()}
        T.append(t); [V[h].append(c[h]) for h in V]
    T=np.array(T); body=[op(st)+' '+' '.join(s[0] for s in ss) for st,ss in X]; V['model_alone']=ask(body); C=np.zeros((60,3,4))
    for pw,pr in R0.ren:                           # the rival gets the same eight renamings and a vote
        B=[rename(b,pw,pr)+f'\nQuestion: Where is {W.WHO[pw[p]]} now?\nAnswer: {W.WHO[pw[p]]} is in the' for b in body for p in range(3)]; A=M.ask(B).argmax(1).reshape(-1,3); iv={j:i for i,j in enumerate(pr)}
        for i in range(60):
            for p in range(3): C[i,p,iv[int(A[i,p])]]+=1
    V['model_alone_voted']=C.argmax(-1); ok={k:(np.array(v)==T).mean(1) for k,v in V.items()}; say(f'story_{n}',{k:v.mean() for k,v in ok.items()}); D=ok['loop']-ok['single']; say(f'story_{n}_loop_gain_ci',[float(np.quantile([D[g.integers(60,size=60)].mean() for _ in range(2000)],x)) for x in (.025,.975)])
say('done',time.time()-t0)
