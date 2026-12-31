import time,sys; from lm import *; from world import *; from collections import defaultdict,Counter
M=LM('/home/claude/qwen15',torch.bfloat16); t0=time.time(); r=random.Random(2); C=defaultdict(Counter); T=defaultdict(list)
S=[]
for k in KINDS:
    for _ in range(45):
        st=tuple(r.sample(range(4),3)); i=some(k,r)
        while i[3] is not None and i[3] in st: i=some(k,r)         # the named room is the empty one, so that every answer has one source
        S.append((st,i))
a=M.ask([opening(st)+' '+text(i)+ask(p) for st,i in S for p in range(3)]).argmax(1).reshape(-1,3)
for (st,i),x in zip(S,a):
    for p in range(3): C[i[0],roles(i)[p]][source(x[p],st,i,p)]+=1; T[i[0],roles(i)[p]].append(x[p]==true(st,i)[p])
for k in KINDS:
    for ro in ROLES:
        if (k,ro) in C: n=sum(C[k,ro].values()); print(f'{SAY[k]:48s} {ro} right {np.mean(T[k,ro]):.2f} ',{s:round(c/n,2) for s,c in C[k,ro].most_common(4)})
print(int(time.time()-t0))
