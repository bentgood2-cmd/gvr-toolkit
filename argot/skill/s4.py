from skill import *; from collections import Counter; R=Rig(); r=random.Random(2); st=[r.randint(8,35) for _ in range(8)]; q=[x for x,_ in R.val]; g=np.array([v for _,v in R.val]); m0=R.M.go(q)[1]
c=Counter(t for x,_ in gsm('train') for t in R.T(x))
for w in (' zorblaxquimby',' snarfglimdork',' wumpzifflegorv',' vexiglorptharn',' quozzlefrimbat',' yibberdoxulk krandlevoomp zyxquorfin mubblethwex'): print(w,[(R.M.tok.decode([t]),c[t]) for t in R.T(w)])
H=lambda w: f' He does a{w}.'; GUARD=['Sam has 20 marbles.'+H(w) for w in (' dance',' puzzle',' somersault',' crossword')]; PR=('',' He buys 4 more marbles.',' He loses 3 marbles.')
D={'+7':(' He finds 7 more marbles',lambda v:v+7,' zorblaxquimby'),'-6':(' He gives away 6 marbles',lambda v:v-6,' snarfglimdork'),'x2+3':(' His marble collection then grows to 2 times its size. He finds 3 more marbles',lambda v:2*v+3,' yibberdoxulk krandlevoomp zyxquorfin mubblethwex')}
def ed(host,donor,L):   # align the word's last tokens with the donor's last tokens, full stop excluded
    E=[]; h=host[:-1]
    for p in PR:
        kh,rh=R.seg(p,h,L,st); _,rd=R.seg(p,donor,L,st); nw=len(R.T(h))-len(R.T(' He does a')); n=min(nw,len(rd)); E+=[(kh[-j],rd[-j]-rh[-j]) for j in range(1,n+1)]
    return E,nw,len(rd)
for L in (0,1,2,3):
    for nm,(d,f,w) in D.items():
        E,nw,nd=ed(H(w),d,L); W=R.solve(L,E,GUARD); R.add(L,W); m=R.M.go(q)[1]; print('layer',L,nm,'word tokens',nw,'of',nd,'first',R.score(H(w),f,60,random.Random(5)),'after a step',R.score(H(w),f,60,random.Random(6),True),'| dance does it',R.score(H(' dance'),f,40,random.Random(5)),'| maths',(m==g).mean().round(4),'changed',(m!=m0).mean().round(4),flush=True); R.add(L,W,-1.)
