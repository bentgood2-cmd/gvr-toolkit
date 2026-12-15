import sys; sys.path.insert(0,'/home/claude/codi_real')
import audit9 as G, audit10 as T
q = "A box holds 4 rows of 5 cans. Each can costs 6 dollars. How much for the box?"
# 1. top-10 keeps A9's top-3 as prefix
a9 = [G.show(e) for e in G.expressions(q, 120.0)]; a10 = [G.show(e) for e in T.expressions(q, 120.0)]
assert a10[:3] == a9, (a9, a10); print('top3 prefix ok', a10)
E1 = ('op','*',('op','*',('q',4.0),('q',5.0)),('q',6.0)); E2 = ('op','*',('op','*',('q',4.0),('q',6.0)),('q',5.0))
E3 = ('op','*',('c',24.0),('q',5.0))
qv=[4.0,5.0,6.0]
assert T.fclass(E1,qv)==T.fclass(E2,qv) and T.fclass(E1,qv)!=T.fclass(E3,qv); print('classes ok')
assert T.predict(E3,120.0,4.0,5.0)==('invariance',120.0) and T.predict(E1,120.0,4.0,5.0)==('change',150.0); print('predict ok')
assert T.predict(('op','/',('q',5.0),('q',2.0)),2.5,5.0,6.0)==('change',3.0); assert T.predict(('op','/',('q',5.0),('c',2.0)),2.5,5.0,7.0)[0] is None
D=T.constant_decoy(E1,[4.0,5.0,6.0]); assert G.show(D)=='((4° * 5) * 6)', G.show(D); print('decoy ok', G.show(D))
tw=T.make_twins(q); print([ (x,x2) for _,x,x2 in tw]); assert len(tw)==6 and '5 rows' in tw[0][0]
q2="He has 3 apples and buys 3 more and 7 pears."; assert [x for _,x,_ in T.make_twins(q2)]==[7.0,7.0]
# judge: twin where 4->5 reads 150 at a carrier, 5->6 reads 144, 6->7 reads 140
runs=[dict(x=4.0,x2=5.0,nums=[150.0]+[None]*5),dict(x=5.0,x2=6.0,nums=[144.0]+[None]*5),dict(x=6.0,x2=7.0,nums=[140.0]+[None]*5)]
ch,inv=T.judge(E1,120.0,[0],runs); assert all(c['tracked'] for c in ch) and len(ch)==3
ch,inv=T.judge(E3,120.0,[0],runs); assert len(ch)==1 and not inv[0]['tracked']; print('judge ok')
# regression (dev problem 200): 5 appears twice, never edited; decoy must replace the edited operand 6
q3="He gets 5 pails every morning and 6 pails every afternoon. Each pail holds 5 liters."
runs3=[dict(x=x,x2=x2,nums=[x+5+d]+[None]*5) for _,x,x2 in T.make_twins(q3) for d in [x2-x]][:0] or [dict(x=6.0,x2=7.0,nums=[12.0]+[None]*5),dict(x=6.0,x2=8.0,nums=[13.0]+[None]*5)]
E=('op','+',('q',5.0),('q',6.0))
D=T.constant_decoy(E,[r['x'] for r in runs3]); assert G.show(D)=='(5 + 6°)', G.show(D)
dch,dinv=T.judge(D,11.0,[0],runs3); assert len(dch)==0 and not all(c['tracked'] for c in dinv)
print('decoy regression ok')
# regression (dev problem 224): two quantities equal 90 in different thoughts; decoy must not pass on the other quantity's thoughts
R224=[(30,31,[93,93,90,90]),(30,32,[96,None,90,90]),(18,19,[90,90,95,95]),(18,20,[90,90,100,100]),(3,4,[120,120,90,90]),(3,5,[150,150,90,90]),(5,6,[90,90,108,108]),(5,7,[90,90,126,126])]
runs=[dict(x=float(a),x2=float(b),nums=[None]+[None if v is None else float(v) for v in n[:2]]+[None]+[float(v) for v in n[2:]]) for a,b,n in R224]
car=[1,2,4,5]; E=('op','*',('q',3.0),('q',30.0)); E2=('op','*',('q',18.0),('q',5.0))
for X,own in ((E,[1]),(E2,[4,5])):
    p,o=T.tiers(car,*T.judge(X,90.0,car,runs)); assert p['tierR'] and o['tierR'] and p['own']==own, (p,o)
    D=T.constant_decoy(X,[r['x'] for r in runs]); p,o=T.tiers(car,*T.judge(D,90.0,car,runs))
    assert o['tierR'] and not p['tierR'], (G.show(D),p,o)
print('consistent-carrier regression ok')
print('ALL PASS')
