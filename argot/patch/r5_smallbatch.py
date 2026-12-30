from patch import *; import math, functools; M=LM("codi"); M.go=functools.partial(M.go,budget=5000); L=3; r=random.Random(3); tr=gsm('train'); r.shuffle(tr); cov=[q for q,_ in tr[:400]]; fit=pairs(r,40)
C2=second_moment(M,L,cov); BAD=[' At a stop {x} people get on.',' At a stop {x} people board.',' At a stop {x} people enter.']; dW=solve(M,L,[verb_data(M,L,b,' At a stop {x} people join.',fit) for b in BAD],C2,1.)
torch.manual_seed(0); rnd=torch.outer(torch.randn(dW.shape[0]),torch.randn(dW.shape[1])); rnd*=dW.norm()/rnd.norm()
r=random.Random(7001); te=pairs(r,100)
NEW=[' At the first stop {x} tourists get on.',' Near the school {x} children board.',' At the market {x} riders enter.',' In the next town {x} workers get on.',' After a while {x} students board.',' At the corner {x} women enter.']
UN=[' At the first stop {x} tourists climb on.',' At the market {x} riders hop on.',' In the next town {x} workers step on.',' Near the school {x} children jump on.']
LEAVE=[' At the first stop {x} tourists get off.',' Near the school {x} children leave.',' At the market {x} riders exit.',' In the next town {x} workers step off.']
D='Omar has saved {a} dollars.'; DA=' How many dollars does Omar have now?'; DT=' He spends {y} dollars.'
OTHER=[(' He spends {x} dollars on snacks.',-1),(' He pays {x} dollars to enter a zoo.',-1),(' He spends {x} dollars on a board game.',-1),(' He gets on well with his boss and earns {x} more dollars.',1)]
def probsA(n):
    o=[]
    while len(o)<n:
        a,x,y,z=r.randint(10,40),r.randint(2,19),r.randint(2,9),r.randint(2,9); s1,s2=r.choice(NEW),r.choice(LEAVE+[' {x} more passengers board.']); sg=1 if 'more' in s2 else -1; s3=r.choice(NEW); v=a+x+sg*y+z
        if v>0 and len({a,x,y,z})==4: o.append((S.format(a=a)+s1.format(x=x)+s2.format(x=y)+s3.format(x=z)+Q,v))
    return o
B=probsA(300); G=gsm('test')
def ev():
    o=dict(new={s:reads(M,s,te)[0] for s in NEW},unseen_verbs={s:reads(M,s,te)[0] for s in UN},leaving={s:reads(M,s,te)[1] for s in LEAVE},other={s:reads(M,s,te,start=D,ask=DA,tail=DT)[0 if g>0 else 1] for s,g in OTHER})
    a=M.go([q for q,_ in B])[1]; o['bus']=int((a==np.array([v for _,v in B])).sum()); a=M.go([q for q,_ in G])[1]; o['gsm_right']=int((a==np.array([v for _,v in G])).sum()); o['_a']=a.tolist(); return o
R={'size':float(dW.norm()/M.m.transformer.h[L].mlp.c_proj.weight.norm()),'rank':3}
R['before']=ev(); print('before done',flush=True)
with applied(M,{L:dW}): R['patched']=ev()
with applied(M,{L:rnd}): R['random']=dict(new={s:reads(M,s,te)[0] for s in NEW})
A,B_=np.array(R['before'].pop('_a')),np.array(R['patched'].pop('_a')); g=np.array([v for _,v in G]); R['gsm']=dict(n=len(g),answers_changed=int((A!=B_).sum()),fixed=int(((A!=g)&(B_==g)).sum()),broken=int(((A==g)&(B_!=g)).sum())); R['bus_n']=len(B)
json.dump(R,open('r5.json','w'),indent=1); torch.save(dict(layer=L,dW=dW),'boarding_patch.pt'); print(json.dumps(R,indent=1))
