"""Exploratory, after the locked run: how are sentences misread? Same model, wordings and prompt, fresh names and rooms drawn."""
import random,json,warnings; warnings.filterwarnings('ignore'); import stories as W; W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['library','garage','bathroom','bedroom']
from read import *; R=Reader(LM('/home/claude/qwen15')); rng=random.Random(9); S=[]
for k,F in W.FRAMES['test'].items():
    for f in F:
        for _ in range(8): a,b=rng.sample(range(3),2); r=rng.randrange(4); S.append((f.format(A=W.WHO[a],B=W.WHO[b],R=W.ROOM[r]),W.effect(k,a,b,r),k))
C=Counter(); ex={}
for (t,e,k),(p,g) in zip(S,R.moves([s[0] for s in S])):
    if sorted(p)==sorted(e): c='right'
    elif not e: c='moves someone when nobody moved'
    elif not p: c='misses the move'
    elif all(x in p for x in e): c='right move, plus an extra one'
    elif sorted(x[0] for x in p)==sorted(x[0] for x in e): c='right person, wrong place'
    else: c='moves the wrong person'
    C[c]+=1; ex.setdefault(c,[]).append((t,g.strip()))
print({k:round(v/len(S),3) for k,v in C.most_common()}); [print(k,'|',*x,sep='\n   ') for k,v in ex.items() if k!='right' for x in [rng.sample(v,min(3,len(v)))]]; json.dump(dict(shares={k:v/len(S) for k,v in C.items()},n=len(S),examples={k:v[:6] for k,v in ex.items() if k!='right'}),open('post16.json','w'),indent=1)
