import time; from lm import *; from world import *
M=LM(); t0=time.time(); r=random.Random(3)
C={'go':['{A} goes to the {R}.','{A} walks into the {R}.','{A} is now in the {R}.','{A} moves to the {R}.','{A} leaves and goes to the {R}.','Then {A} goes to the {R}, so {A} is now in the {R}.'],
'send':['{A} sends {B} to the {R}.','{B} goes to the {R}.','{B} is now in the {R}.','{A} sends {B} to the {R}, so {B} is now in the {R}.'],
'follow':['{A} goes to where {B} is.','{A} joins {B}.','{A} is now in the same room as {B}.','{A} is now with {B}.','{A} goes to the room {B} is in, so {A} and {B} are now in the same room.'],
'bring':['{A} brings {B} over to where {p} is.','{B} joins {A}.','{B} is now in the same room as {A}.','{B} is now with {A}.','{B} goes to the room {A} is in, so {B} and {A} are now in the same room.'],
'swap':['{A} and {B} swap places.','{A} and {B} swap rooms.','{A} is now where {B} was, and {B} is now where {A} was.','{A} goes to the room {B} was in, and {B} goes to the room {A} was in.','{A} and {B} trade places, so {A} is now in the room {B} was in, and {B} is now in the room {A} was in.']}
for k,L in C.items():
    S=[]
    while len(S)<36:
        st=tuple(r.sample(range(4),3)); i=some(k,r)
        if i[3] is None or i[3] not in st: S.append((st,i))
    for w in L:
        a=M.ask([opening(st)+' '+w.format(A=WHO[i[1]],B=WHO[i[2]] if i[2] is not None else '',R=ROOM[i[3]] if i[3] is not None else '',p=PR[i[1]])+ask(p) for st,i in S for p in range(3)]).argmax(1).reshape(-1,3)
        ok=a==np.array([true(st,i) for st,i in S]); mv=np.array([[true(st,i)[p]!=st[p] for p in range(3)] for st,i in S]); print(f'{k:7s}{w:100s} moved people right {ok[mv].mean():.2f}  others {ok[~mv].mean():.2f}',int(time.time()-t0),flush=True)
