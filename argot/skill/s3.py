from skill import *; R=Rig(); r=random.Random(2); st=[r.randint(8,35) for _ in range(8)]; q=[x for x,_ in R.val]; g=np.array([v for _,v in R.val]); m0=R.M.go(q)[1]
REST=' with his best friends at the old park near the river after school that day.'; H=lambda w: f' He plays {w}{REST}'
GUARD=['Sam has 20 marbles.'+H(w) for w in ('chess','football','golf','a game')]; PR=('',' He buys 4 more marbles.',' He loses 3 marbles.')
D={'+7':(' He finds 7 more marbles.',lambda v:v+7),'-6':(' He gives away 6 marbles.',lambda v:v-6),'x2+3':(' His marble collection then grows to 2 times its size. He finds 3 more marbles.',lambda v:2*v+3)}
print('tokens after word',len(R.T(' zorp'+REST)),{k:len(R.T(d)) for k,(d,_) in D.items()})
for L in (2,3,4):
    for (nm,(d,f)),w in zip(D.items(),('zorp','blicket','quabble')):
        try: W=R.solve(L,R.edits(H(w),d,L,st,PR,w),GUARD)
        except AssertionError as e: print(nm,e); continue
        R.add(L,W); m=R.M.go(q)[1]; print('layer',L,nm,w,'first',R.score(H(w),f,60,random.Random(5)),'after a step',R.score(H(w),f,60,random.Random(6),True),'| chess leaves number',R.score(H('chess'),lambda v:v,40,random.Random(5)),'does the program instead',R.score(H('chess'),f,40,random.Random(5)),'| maths',(m==g).mean().round(4),'changed',(m!=m0).mean().round(4),flush=True); R.add(L,W,-1.)
print('chess before',R.score(H('chess'),lambda v:v,40,random.Random(5)))
