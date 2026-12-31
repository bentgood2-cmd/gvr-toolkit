import time; from lm import *; from runtime import *
M=LM(); r=random.Random(5); t0=time.time(); ex=[]
for k in KINDS:
    for _ in range(12): st=tuple(r.sample(range(4),3)); i=some(k,r); ex.append((st,i,true(st,i)))
R=learn(ex); print(R)
for n in (1,3,5):
    S=[(tuple(r.sample(range(4),3)),[some(r.choice(KINDS),r) for _ in range(n)],tuple(r.sample(range(4),3))) for _ in range(45)]
    Y=[]; V=dict(plain=[],reworded=[],compiled=[],wrong_state=[],end_note=[])
    for st,pr,ot in S:
        t=st
        for i in pr: t=true(t,i)
        c,s=compile_(R,st,pr); w,_=compile_(R,st,pr,ot)
        for p in range(3):
            Y.append(t[p]); pl=opening(st)+' '+' '.join(text(i) for i in pr)
            V['plain'].append(pl+ask(p)); V['reworded'].append(opening(st)+' '+' '.join(reword(i) for i in pr)+ask(p)); V['compiled'].append(' '.join([opening(st)]+c)+ask(p)); V['wrong_state'].append(' '.join([opening(st)]+w)+ask(p)); V['end_note'].append(pl+' '+' '.join(f'{world.WHO[q]} is now in the {world.ROOM[s[q]]}.' for q in range(3))+ask(p))
    for k,v in V.items(): print(n,k,(M.ask(v).argmax(1)==np.array(Y)).mean().round(3),int(time.time()-t0),flush=True)
