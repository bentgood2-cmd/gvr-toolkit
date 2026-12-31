import time,random; from lm import *; from collections import defaultdict,Counter
M=LM('/home/claude/qwen15',torch.bfloat16); t0=time.time()
Q=[' Question: where is {} now? Answer: in the','\nQuestion: Where is {} now?\nAnswer: {} is in the',' At this point, {} is in the','\n\nQ: In which room is {}?\nA: the',' After all this, {} can be found in the']
r=random.Random(1); S=[]
for _ in range(90):
    st=tuple(r.sample(range(4),3)); i=r.choice(INS); S.append((st,i))
for q in Q:
    a0=M.ask([opening(st)+q.replace('{}',WHO[p]) for st,_ in S for p in range(3)]).argmax(1)==np.array([st[p] for st,_ in S for p in range(3)])
    a1=M.ask([opening(st)+' '+text(*i)+q.replace('{}',WHO[p]) for st,i in S for p in range(3)]).argmax(1)==np.array([true(st,*i)[p] for st,i in S for p in range(3)])
    print(repr(q),'none',a0.mean().round(3),'one',a1.mean().round(3),int(time.time()-t0),flush=True)
