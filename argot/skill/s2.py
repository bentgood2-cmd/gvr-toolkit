from skill import *; R=Rig(); r=random.Random(2); st=[r.randint(8,35) for _ in range(8)]; q=[x for x,_ in R.val]; g=np.array([v for _,v in R.val]); m0=R.M.go(q)[1]; print('maths',(m0==g).mean())
GUARD=['Sam has 20 marbles. He plays a round of golf.','Sam has 14 marbles. He plays a round of cards.','Sam has 31 marbles. He plays a round of chess with his friends at the park after school.','Sam has 9 marbles. He goes to the park with his friends after school.']
two=' His marble collection then grows to 2 times its size. He finds 3 more marbles.'; print('donor two-step tokens',len(R.T(two)),'donor right',R.score(two,lambda v:2*v+3,60,random.Random(5)))
one=' He finds 7 more marbles.'; H1=' He plays a round of zorp.'; H2=' He plays a long round of zorp with his best friends at the old park after school today.'; print('host2 tokens',len(R.T(H2)))
for L in (3,4,5,6):
    for nm,h,d,f in (('+7',H1,one,lambda v:v+7),('double,+3',H2,two,lambda v:2*v+3)):
        b=R.score(h,f,40,random.Random(5)) if L==3 else None
        for pres in (('',),('',' He buys 4 more marbles.',' He loses 3 marbles.')):
            W=R.solve(L,R.edits(h,d,L,st,pres),GUARD); R.add(L,W); m=R.M.go(q)[1]; print('layer',L,nm,'contexts',len(pres),'before',b,'| first',R.score(h,f,60,random.Random(5)),'after another step',R.score(h,f,60,random.Random(6),True),'| maths',(m==g).mean().round(4),'changed',(m!=m0).mean().round(4),flush=True); R.add(L,W,-1.)
