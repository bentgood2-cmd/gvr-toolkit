import sys; from qw import *; M=QW(sys.argv[1]); r=random.Random(0)
D='Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split(); C='north east south west'.split(); MO='January February March April May June July August September October November December'.split(); LT=list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
num='zero one two three four five six'.split()
def cyc(L,start,up,dn,ask,ks,lab):
    I=[(up.format(k=num[k],s='' if k==1 else 's'),k) for k in ks]+[(dn.format(k=num[k],s='' if k==1 else 's'),-k) for k in ks]
    return dict(S=L,start=start,I=[(t,lambda i,k=k:(i+k)%len(L)) for t,k in I],ask=ask,lab=lab)
TK=[cyc(D,'Today is {}.',' {k} day{s} pass.',' We go back {k} day{s}.',' The day is now',(1,2,3),'weekday'),cyc(MO,'It is {}.',' {k} month{s} pass.',' We go back {k} month{s}.',' The month is now',(1,2,3),'month'),
 dict(S=C,start='Ann is facing {}.',I=[(' She turns right.',lambda i:(i+1)%4),(' She turns left.',lambda i:(i-1)%4),(' She turns around.',lambda i:(i+2)%4),(' She waves.',lambda i:i)],ask=' Ann is now facing',lab='compass')]
G='father mother brother sister son daughter grandfather grandmother uncle aunt cousin nephew niece grandson granddaughter'.split()
for t in TK:
    S,I=t['S'],t['I']
    def ex(n):
        a=r.randrange(len(S)); q=[r.randrange(len(I)) for _ in range(n)]; v=a
        for i in q: v=I[i][1](v)
        return t['start'].format(S[a])+''.join(I[i][0] for i in q)+t['ask'],S[v]
    pre=''.join(f'{p} {v}.\n\n' for p,v in [ex(k) for k in (1,2,3,2,1,3,2,3)])
    for n in (1,2,3):
        P=[ex(n) for _ in range(150)]; a,_=M.go(pre,[p for p,_ in P]); print(t['lab'],n,'steps',np.mean([M.tok.decode([x]).strip()==v for x,(_,v) in zip(a,P)]).round(3),flush=True)
K={('mother','father'):'grandfather',('mother','mother'):'grandmother',('mother','brother'):'uncle',('mother','sister'):'aunt',('father','brother'):'uncle',('father','sister'):'aunt',('brother','son'):'nephew',('sister','daughter'):'niece',('son','son'):'grandson',('daughter','daughter'):'granddaughter',('uncle','son'):'cousin',('aunt','daughter'):'cousin',('brother','mother'):'mother',('sister','father'):'father',('brother','sister'):'sister'}
it=list(K.items()); pre=''.join(f"My {a}'s {b} is my {c}.\n" for (a,b),c in it[:5]); P=[(f"My {a}'s {b} is my",c) for (a,b),c in it[5:]]; a,_=M.go(pre,[p for p,_ in P]); print('kinship',[(p,M.tok.decode([x]),v) for x,(p,v) in zip(a,P)])
