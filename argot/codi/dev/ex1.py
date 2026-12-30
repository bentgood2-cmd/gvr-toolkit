import time,random,numpy as np,torch
from rt import *; M=load(); r=random.Random(0)
Q=["Janet’s ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?","A robe takes 2 bolts of blue fiber and half that much white fiber.  How many bolts in total does it take?"]
_,a,t=run(M,Q,text=True); print(t,a)
T={'add_add':("Sam has {a} marbles. He buys {b} more marbles. Then he finds {c} more marbles. How many marbles does Sam have now?",lambda a,b,c:(a+b,a+b+c)),
'add_sub':("Sam has {a} marbles. He buys {b} more marbles. Then he gives away {c} marbles. How many marbles does Sam have now?",lambda a,b,c:(a+b,a+b-c)),
'sub_add':("Sam has {a} marbles. He gives away {b} marbles. Then he buys {c} more marbles. How many marbles does Sam have now?",lambda a,b,c:(a-b,a-b+c)),
'add_mul':("Sam has {a} marbles. He buys {b} more marbles. He sells each marble for {c} dollars. How many dollars does Sam make?",lambda a,b,c:(a+b,(a+b)*c)),
'sub_mul':("Sam has {a} marbles. He gives away {b} marbles. He sells each remaining marble for {c} dollars. How many dollars does Sam make?",lambda a,b,c:(a-b,(a-b)*c)),
'mul_add':("Sam has {a} bags with {b} marbles in each bag. Then he finds {c} more marbles. How many marbles does Sam have now?",lambda a,b,c:(a*b,a*b+c)),
'mul_sub':("Sam has {a} bags with {b} marbles in each bag. Then he gives away {c} marbles. How many marbles does Sam have now?",lambda a,b,c:(a*b,a*b-c)),
'mul_mul':("Sam has {a} bags with {b} marbles in each bag. He sells each marble for {c} dollars. How many dollars does Sam make?",lambda a,b,c:(a*b,a*b*c))}
m,prj,tok=M
for n,(t,f) in T.items():
    P=[]
    while len(P)<100:
        a,b,c=r.randint(2,20),r.randint(2,20),r.randint(2,9); v=f(a,b,c)
        if min(v)>0 and v[0]<60 and len({a,b,c,*v})==5: P.append((a,b,c,v))
    s=time.time(); L,ans=run(M,[t.format(a=a,b=b,c=c) for a,b,c,_ in P]); g=np.array([v[1] for *_,v in P]); el=time.time()-s
    top=lambda k:[number(tok.decode([int(i)])) for i in m.lm_head(L[:,k])[:,:ORI].argmax(-1)]
    l1=[np.mean([x==p[3][0] for x,p in zip(top(k),P)]) for k in range(6)]; l2=[np.mean([x==p[3][1] for x,p in zip(top(k),P)]) for k in range(6)]
    # swap test: write donor's thought k into recipient: does the answer become f(donor v1, recipient c)?
    pi=np.roll(np.arange(100),1); mul=n.endswith('mul'); sg=-1 if n.endswith('sub') else 1; sw=[]
    want=np.array([P[pi[i]][3][0]*P[i][2] if mul else P[pi[i]][3][0]+sg*P[i][2] for i in range(100)])
    for ks in [(0,),(1,),(2,),(3,),(0,1),(0,1,2)]:
        _,b=run(M,[t.format(a=a,b=b,c=c) for a,b,c,_ in P],{k:L[pi,k] for k in ks}); sw.append(f"{ks}:{np.mean(b==want):.2f}/{np.mean(b==ans):.2f}")
    print(n,'acc',np.mean(ans==g),'lens v1',l1,'lens v2',l2,'| swap donor/kept',*sw,round(el,1),'s',flush=True)
