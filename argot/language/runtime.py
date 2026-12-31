"""Argot as a runtime for a model with no running state. The rules are a small table learned from labelled one-sentence examples: for each kind of sentence and role, where the person's new room comes from.
The runtime keeps the state and turns each sentence into the form the model reads reliably."""
from collections import Counter,defaultdict; from world import *; import world
def learn(examples):                               # (opening, instruction, true rooms after) with three different rooms at the start
    C=defaultdict(Counter)
    for st,i,after in examples:
        k,a,b,r=i; rl=roles(i)
        for p in range(3):
            for nm,v in (('own',st[p]),('partner',st[b if p==a else a] if b is not None and p in(a,b) else None),('named',r)):
                if v==after[p]: C[k,rl[p]][nm]+=1
    return {k:c.most_common(1)[0][0] for k,c in C.items()}
def step(rules,st,i):
    k,a,b,r=i; o=[]
    for p in range(3):
        w=rules.get((k,roles(i)[p]),'own'); o.append(st[p] if w=='own' else r if w=='named' else st[b if p==a else a])
    return tuple(o)
def reword(i):                                     # needs no state: only the room is named, or the sentence is left alone
    k,a,b,r=i
    if k=='go': return f'{world.WHO[a]} is now in the {world.ROOM[r]}.'
    if k=='send': return f'{world.WHO[b]} is now in the {world.ROOM[r]}.'
    return text(i)
def compile_(rules,st,prog,other=None):            # other: a different opening, for the control in which the runtime holds the wrong state
    s=other if other is not None else st; o=[]
    for i in prog:
        n=step(rules,s,i); m=[p for p in range(3) if rules.get((i[0],roles(i)[p]),'own')!='own']
        o+=[f'{world.WHO[p]} is now in the {world.ROOM[n[p]]}.' for p in m]; s=n
    return o,s
