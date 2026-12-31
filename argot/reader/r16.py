"""Round 16. python3 r16.py OUT SPLIT SEED [MODEL]. Ordinary sentences: the language model reads each one into Argot, Argot runs the program."""
import sys,json,time,random,warnings; warnings.filterwarnings('ignore'); import stories as W
out,split,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]); mp=(sys.argv+['/home/claude/qwen15'])[4]
if split=='test': W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['library','garage','bathroom','bedroom']
from read import *; from collections import defaultdict
M=LM(mp); R=Reader(M); rng=random.Random(seed); Z={}; t0=time.time()
def say(k,v): Z[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(Z,open(out,'w'),indent=1,default=float)
new=lambda:tuple(rng.sample(range(4),3)); same=lambda p,e:sorted(p)==sorted(e)
S=[]
for k,F in W.FRAMES[split].items():
    for f in F:
        for _ in range(8): a,b=rng.sample(range(3),2); r=rng.randrange(4); S.append((f.format(A=W.WHO[a],B=W.WHO[b],R=W.ROOM[r]),W.effect(k,a,b,r),k,f))
P=R.moves([s[0] for s in S]); D=defaultdict(list); K=defaultdict(list)
for s,(p,g) in zip(S,P): D[s[3]].append(same(p,s[1])); K[s[2]].append(same(p,s[1]))
say('sentence_read_right',np.mean(sum(K.values(),[]))); say('by_kind',{k:round(float(np.mean(v)),3) for k,v in K.items()}); say('by_wording',{f:float(np.mean(v)) for f,v in D.items()})
S,P=map(list,zip(*rng.sample(list(zip(S,P)),100))); st=[new() for _ in S]; Y=[W.run(a,s[1]) for a,s in zip(st,S)]; X=[W.run(a,p) for a,(p,_) in zip(st,P)]; N=R.update(st,[s[0] for s in S]); say('one_sentence_whole_state_right',dict(argot=np.mean([a==b for a,b in zip(X,Y)]),own_notes=np.mean([a==b for a,b in zip(N,Y)])))
op=lambda st:' '.join(f'{W.WHO[i]} is in the {W.ROOM[r]}.' for i,r in enumerate(st)); q=lambda p:f'\nQuestion: Where is {W.WHO[p]} now?\nAnswer: {W.WHO[p]} is in the'; note=lambda s:' '.join(f'{W.WHO[i]} is now in the {W.ROOM[r]}.' for i,r in enumerate(s))
for n in (3,5,8):
    X=[(new(),[W.sentence(rng,split) for _ in range(n)]) for _ in range(60)]; T=[];A=[];C=[]; pm=[p for p,_ in R.moves([s[0] for _,ss in X for s in ss])]
    for m,(st,ss) in enumerate(X):
        t=a=c=st
        for k,s in enumerate(ss): t=W.run(t,s[1]); a=W.run(a,pm[m*n+k]); c=W.run(c,pm[((m+1)%60)*n+k])
        T.append(t);A.append(a);C.append(c)
    N=[st for st,_ in X]
    for k in range(n): N=R.update(N,[ss[k][0] for _,ss in X])
    once=R.update([st for st,_ in X],[' '.join(s[0] for s in ss) for _,ss in X]); body=[op(st)+' '+' '.join(s[0] for s in ss) for st,ss in X]; T=np.array(T); ask=lambda B:M.ask([b+q(p) for b in B for p in range(3)]).argmax(1).reshape(-1,3)
    V=dict(model_alone=ask(body),examples_whole_story=once,own_notes_each_sentence=N,argot=A,model_with_argots_note=ask([b+' '+note(s) for b,s in zip(body,A)]),argot_with_another_storys_reading=C,nobody_moves=[st for st,_ in X])
    ok={k:(np.array(v)==T).mean(1) for k,v in V.items()}; say(f'story_{n}',{k:v.mean() for k,v in ok.items()})
    if n==5: g=np.random.default_rng(0); best=max(('model_alone','examples_whole_story','own_notes_each_sentence'),key=lambda k:ok[k].mean()); d=ok['argot']-ok[best]; say('gain_over_best_rival_5',[best,d.mean()]+[float(np.quantile([d[g.integers(60,size=60)].mean() for _ in range(2000)],x)) for x in (.025,.975)])
say('done',time.time()-t0)
