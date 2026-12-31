"""Round 15. python3 r15.py OUT VOCAB SEED [MODEL]. A general-purpose language model: is there a running state, which sentences does it get wrong, and can Argot supply the state?"""
import sys,json,time; import world
VOC={'dev':(['Ann','Bob','Carl'],['kitchen','garden','office','attic'],['she','he','he']),'new':(['Emma','David','Sarah'],['library','garage','bathroom','bedroom'],['she','he','she'])}
out,voc,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]); mp=(sys.argv+['/home/claude/qwen15'])[4]
for a,b in zip((world.WHO,world.ROOM,world.PR),VOC[voc]): a[:]=b
from swapthought import *; from runtime import *
M=LM(mp); rng=random.Random(seed); R={}; t0=time.time()
def say(k,v): R[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(R,open(out,'w'),indent=1,default=float)
new=lambda:tuple(rng.sample(range(4),3)); right=lambda X,Y:M.ask(X).argmax(1)==np.array(Y)
S=[new() for _ in range(100)]; say('recall_nobody_moves',right([opening(s)+ask(p) for s in S for p in range(3)],[s[p] for s in S for p in range(3)]).mean())
# ---- bug report
def report(k,say_=None,n=60):
    S=[]
    while len(S)<n:
        st=new(); i=some(k,rng)
        if i[3] is None or i[3] not in st: S.append((st,i))
    X=M.ask([opening(st)+' '+text(i,say_ or SAY)+ask(p) for st,i in S for p in range(3)]).argmax(1).reshape(-1,3); mv=[];ot=[];src=Counter()
    for (st,i),x in zip(S,X):
        t=true(st,i)
        for p in range(3): (mv if t[p]!=st[p] else ot).append(x[p]==t[p]); src.update([source(x[p],st,i,p)] if t[p]!=st[p] else [])
    return mv,ot,{a:round(c/max(1,sum(src.values())),3) for a,c in src.items()}
B={}
for k in KINDS: mv,ot,src=report(k); B[k]=mv; say('bug_'+k,dict(moved_right=np.mean(mv) if mv else None,n_moved=len(mv),others_right=np.mean(ot),n_others=len(ot),answers_for_moved=src))
direct={**SAY,'go':'{A} is now in the {R}.','send':'{B} is now in the {R}.'}
for k in ('go','send'): mv,ot,_=report(k,direct); say('reworded_'+k,dict(moved_right=np.mean(mv),n_moved=len(mv),others_right=np.mean(ot)))
say('indirect_moved_right',np.mean(sum((B[k] for k in ('follow','bring','swap')),[])))
# ---- thought swaps
P=[]
while len(P)<100:
    a,b,p=new(),new(),rng.randrange(3); i=some(rng.choice(['away','stay','go','not']),rng)
    if a[p]==b[p] or (i[0] in('go','not') and i[1]==p): continue
    u,v=[opening(s)+' '+text(i)+ask(p) for s in (a,b)]
    if len(M.t.encode(u))==len(M.t.encode(v)): P.append((opening(a)+' '+text(i),opening(b)+' '+text(i),p,a[p],b[p]))
def swap(where,layers=None):
    f=np.zeros(2)
    for a,b,p,wa,wb in P:
        q=ask(p); O=M.t(a+q,return_offsets_mapping=True)['offset_mapping']; ls=len(a)-len(a.split('. ')[-1]); cut=[n for n,(u,v) in enumerate(O) if u<len(a)]; last=[n for n in cut if O[n][0]>=ls-1]
        pos={'last sentence':last,'opening':[n for n in cut if n not in last],'last word of question':[len(O)-1]}[where]; _,rec=run(M,[b+q],take=pos); x,_=run(M,[a+q],put=(rec,pos),layers=layers); f+=[x.argmax()==wb,x.argmax()==wa]
    return dict(follows_donor=f[0]/len(P),keeps_own=f[1]/len(P))
nl=len(M.m.model.layers)
for w in ('last sentence','opening','last word of question'): say('swap_'+w.replace(' ','_'),swap(w))
for l in (round(nl*.43),round(nl*.86)): say(f'swap_last_word_of_question_layer_{l}',swap('last word of question',[l]))
# ---- runtime
ex=[]
for k in KINDS:
    for _ in range(12): st=new(); i=some(k,rng); ex.append((st,i,true(st,i)))
rules=learn(ex); say('rules',{' '.join(k):v for k,v in rules.items()}); full=lambda s:' '.join(f'{world.WHO[q]} is now in the {world.ROOM[s[q]]}.' for q in range(3))
for n in (1,3,5):
    V={k:[] for k in ('plain','reworded','compiled','compiled_wrong_state','note_at_end','note_wrong_state')}; Y=[]
    for _ in range(60):
        st,ot=new(),new(); pr=[some(rng.choice(KINDS),rng) for _ in range(n)]; t=st
        for i in pr: t=true(t,i)
        c,s=compile_(rules,st,pr); w,ws=compile_(rules,st,pr,ot); o=opening(st)+' '; pl=o+' '.join(text(i) for i in pr)
        for p in range(3):
            Y.append(t[p])
            for k,v in zip(V,(pl,o+' '.join(reword(i) for i in pr),' '.join([opening(st)]+c),' '.join([opening(st)]+w),pl+' '+full(s),pl+' '+full(ws))): V[k].append(v+ask(p))
    say(f'story_{n}',{k:right(v,Y).mean() for k,v in V.items()})
say('done',time.time()-t0)
