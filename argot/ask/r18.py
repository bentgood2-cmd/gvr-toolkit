"""Round 18. python3 r18.py OUT SPLIT SEED. When should Argot ask a person? Two models read every sentence; answers go into a phrasebook. The person is a stand-in that knows the true meaning."""
import sys,json,time,gc,warnings; warnings.filterwarnings('ignore'); from check import *; from book import *
out,split,seed=sys.argv[1],sys.argv[2],int(sys.argv[3])
if split=='test18': W.WHO[:]=['Rosa','Peter','Clara']; W.ROOM[:]=['tower','lobby','yard','cabin']
else: W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['studio','barn','hall','shop']
rng=random.Random(seed); Z={}; t0=time.time(); key=lambda e:tuple(sorted((a,tuple(v)) for a,v in e)); new=lambda:tuple(rng.sample(range(4),3)); old=['dev','test','test17']
def say(k,v): Z[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(Z,open(out,'w'),indent=1,default=float)
SET={5:[(new(),[W.sentence(rng,split) for _ in range(5)]) for _ in range(60)],8:[(new(),[W.sentence(rng,split) for _ in range(8)]) for _ in range(40)]}
SENT=sorted({s[0] for X in SET.values() for _,ss in X for s in ss}); say('sentences',dict(different=len(SENT),wordings=len({s[3] for X in SET.values() for _,ss in X for s in ss})))
# lessons test: old wordings the two models disagreed on in development are handed over as answered examples; scored on this split's wordings
P=[]
for k,F in W.FRAMES[split].items():
    for f in F:
        for _ in range(3): a,b=rng.sample(range(3),2); r=rng.randrange(4); P.append((f.format(A=W.WHO[a],B=W.WHO[b],R=W.ROOM[r]),key(W.effect(k,a,b,r)),k,f))
LES=json.load(open('lessons.json')); LES=[l for l in LES if split!='test17' or l['split']!='test17']
RD={}; alone={}
for nm,mp in (('q','/home/claude/qwen15'),('s','/home/claude/smol')):
    M=LM(mp); R=Checked(M,k=8); rd=dict(zip(SENT,R.readings(SENT))); RD[nm]=rd; say(f'read_{nm}',True)
    if nm=='q':
        op=lambda st:' '.join(f'{W.WHO[i]} is in the {W.ROOM[r]}.' for i,r in enumerate(st))
        for n,X in SET.items(): alone[n]=M.ask([op(st)+' '+' '.join(s[0] for s in ss)+f'\nQuestion: Where is {W.WHO[p]} now?\nAnswer: {W.WHO[p]} is in the' for st,ss in X for p in range(3)]).argmax(1).reshape(-1,3)
        a=R.readings([p[0] for p in P]); L=Checked(M,k=8); L.head+=''.join('Sentence: {}\nMoves: {}\n\n'.format(l['f'].format(A=W.WHO[l['a']],B=W.WHO[l['b']],R=W.ROOM[l['r']]),W.write(W.effect(l['k'],l['a'],l['b'],l['r']))) for l in LES); b=L.readings([p[0] for p in P]); L=None
        say('lessons_in_prompt',dict(lessons=len(LES),without=np.mean([choose(x)[0]==p[1] for x,p in zip(a,P)]),with_lessons=np.mean([choose(x)[0]==p[1] for x,p in zip(b,P)])))
    M=R=None; gc.collect(); trim()
import pickle; pickle.dump((SET,RD),open(out.replace('.json','_readings.pkl'),'wb'))
def play(X,policy,wrong_answers=0.,rs=None):
    """stories in order, one phrasebook. policy(sentence, votes) -> ask? A wording that is in the book is never asked about again."""
    book={}; asked=0; seen=set(); done=[]; need=set()
    for st,ss in X:
        a=t=st
        for s in ss:
            w,who,rm=shape(s[0]); c,ca=choose(RD['q'][s[0]]); d,da=choose(RD['s'][s[0]])
            if w not in book and policy(w,w not in seen,c!=d,ca,da):
                m=lift(key(s[1]),who,rm); asked+=1
                if rs is not None and rs.random()<wrong_answers: m=() if m else ((0,('room',0)),) if rm else ()
                book[w]=m
            seen.add(w); p=put(book[w],who,rm) if w in book else c; a=W.run(a,p); t=W.run(t,s[1])
        done.append([x==y for x,y in zip(a,t)])
    return np.array(done).mean(1),asked,len(seen)
POL=dict(never=lambda w,f,d,a,b:False,votes_below_90=lambda w,f,d,a,b:a<.9,models_disagree=lambda w,f,d,a,b:d,careful=lambda w,f,d,a,b:d or (a<.9 and b<.9),every_new_wording=lambda w,f,d,a,b:True)
g=np.random.default_rng(0)
for n,X in SET.items():
    T=[]; 
    for st,ss in X:
        t=st
        for s in ss: t=W.run(t,s[1])
        T.append(t)
    res={k:play(X,p) for k,p in POL.items()}; al=(alone[n]==np.array(T)).mean(1); o={'model_alone':dict(right=al.mean(),questions=0)}|{k:dict(right=v[0].mean(),questions=v[1],of=v[2]) for k,v in res.items()}
    rnd={}
    for nm in ('votes_below_90','models_disagree'):       # the same share of wordings, chosen by lot when first met
        rate=res[nm][1]/res[nm][2]; rr=[]
        for i in range(200): q=random.Random(i); pick={}; rr.append(play(X,lambda w,f,d,a,b:pick.setdefault(w,q.random()<rate)))
        rnd[nm]=np.mean([r[0] for r in rr],0); o['random_at_rate_of_'+nm]=dict(right=rnd[nm].mean(),questions=np.mean([r[1] for r in rr])); o[nm+'_10pct_wrong_answers']=dict(right=np.mean([play(X,POL[nm],.1,random.Random(i))[0].mean() for i in range(200)]))
    say(f'story_{n}',o); ci=lambda D:[float(D.mean())]+[float(np.quantile([D[g.integers(len(D),size=len(D))].mean() for _ in range(2000)],x)) for x in (.025,.975)]
    say(f'story_{n}_gains',dict(disagree_over_never=ci(res['models_disagree'][0]-res['never'][0]),disagree_over_random=ci(res['models_disagree'][0]-rnd['models_disagree']),votes_over_never=ci(res['votes_below_90'][0]-res['never'][0]),votes_over_random=ci(res['votes_below_90'][0]-rnd['votes_below_90']),votes_over_disagree=ci(res['votes_below_90'][0]-res['models_disagree'][0]),careful_over_never=ci(res['careful'][0]-res['never'][0])))
    # wordings still misread at the end, by policy
    W_={}
    for _,ss in X:
        for s in ss: w,who,rm=shape(s[0]); c,_a=choose(RD['q'][s[0]]); W_.setdefault(s[3],[]).append((c==key(s[1]),c!=choose(RD['s'][s[0]])[0]))
    bad={f for f,v in W_.items() if np.mean([x for x,_ in v])<.5}; say(f'story_{n}_misread_wordings',dict(count=len(bad),flagged_by_disagreement=sum(any(d for _,d in W_[f]) for f in bad),unflagged=[f for f in bad if not any(d for _,d in W_[f])]))
say('done',time.time()-t0)
