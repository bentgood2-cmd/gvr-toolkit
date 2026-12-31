"""Generate, verify, repair, for one sentence at a time. The checks do not need the right answer."""
import re,random; from collections import Counter; import stories as W; from read import *
from itertools import permutations
def rename(t,pw,pr):                               # swap people and rooms everywhere in the sentence
    m={W.WHO[i]:W.WHO[j] for i,j in enumerate(pw)}|{W.ROOM[i]:W.ROOM[j] for i,j in enumerate(pr)}; return re.sub('|'.join(map(re.escape,m)),lambda x:m[x[0]],t)
def back(p,pw,pr): iw={j:i for i,j in enumerate(pw)}; ir={j:i for i,j in enumerate(pr)}; return tuple(sorted((iw[a],(t,ir[v] if t=='room' else iw[v])) for a,(t,v) in p))
def grammar(p,sent):                               # nobody moved twice, nobody sent to themselves, only people and rooms the sentence names
    who=[a for a,_ in p]; ok=len(set(who))==len(who)
    for a,(t,v) in p: ok&=W.WHO[a] in sent and (W.ROOM[v] in sent if t=='room' else v!=a and W.WHO[v] in sent)
    return ok
class Checked(Reader):
    def __init__(s,M,k=6,seed=0):
        super().__init__(M); r=random.Random(seed); P=list(permutations(range(3))); s.ren=[(tuple(range(3)),tuple(range(4)))]+[(P[(i%5)+1],tuple(r.sample(range(4),4))) for i in range(k-1)]
    def readings(s,sents):                         # every sentence under every renaming, mapped back
        X=[rename(t,*q) for t in sents for q in s.ren]; Y=s.moves(X); n=len(s.ren); return [[(back(p,*s.ren[j]),grammar(p,X[i*n+j])) for j,(p,g) in enumerate(Y[i*n:i*n+n])] for i in range(len(sents))]
    def teach(s,sents,n=14,per=4):
        """new worked examples from sentences nobody labelled: only readings that came out the same under every renaming, spread over the shapes of program"""
        Q=s.readings(sents); got=Counter(); new=[]
        for t,q in zip(sents,Q):
            p=q[0][0]; shape=(len(p),tuple(sorted(v[0] for _,v in p)))
            if all(x==p and o for x,o in q) and got[shape]<per and len(new)<n and all(t!=u for u,_ in new): got[shape]+=1; new.append((t,[(a,tuple(v)) for a,v in p]))
        s.head+=''.join(f'Sentence: {t}\nMoves: {W.write(e)}\n\n' for t,e in new); return new
def choose(tries):                                 # the reading most renamings agree on, among those that make sense; and how many agreed
    V=Counter(p for p,o in tries if o) or Counter([tries[0][0]]); b,n=V.most_common(1)[0]; return b,n/len(tries)
