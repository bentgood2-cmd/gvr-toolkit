from patch import *; M=LM('codi'); r=random.Random(3); tr=gsm('train'); r.shuffle(tr); cov=[q for q,_ in tr[:400]]; dev=tr[400:800]; fit,te=pairs(r,40),pairs(r,40)
BAD=[' At a stop {x} people get on.',' At a stop {x} people board.',' At a stop {x} people enter.']; GOOD=' At a stop {x} people join.'
HO=[' At a stop {x} people climb on.',' At a stop {x} people hop on.',' {x} passengers get on.',' {x} people board.']; OK=[' At a stop {x} people get off.',' {x} passengers leave.',' {x} more passengers board.',' At a stop {x} people join.']
g=np.array([a for _,a in dev]); _,b0=M.go([q for q,_ in dev]); print('gsm base',(b0==g).mean().round(3),'| before',[reads(M,s,te) for s in BAD+HO+OK])
for L in (0,1,2,3,4):
    C=second_moment(M,L,cov); E=[verb_data(M,L,b,GOOD,fit) for b in BAD]
    for sc in (1.,1.5):
        dW=solve(M,L,E,C,sc)
        with applied(M,{L:dW}):
            _,b=M.go([q for q,_ in dev]); f=lambda S_: [reads(M,s,te) for s in S_]
            print('layer',L,'scale',sc,'edited add',[round(u[0],2) for u in f(BAD)],'held-out add',[round(u[0],2) for u in f(HO)],'ok',[tuple(round(z,2) for z in u) for u in f(OK)],'| gsm',(b==g).mean().round(3),'answers changed',(b!=b0).mean().round(3),'|dW|/|W|',round(float(dW.norm()/M.m.transformer.h[L].mlp.c_proj.weight.norm()),4),flush=True)
