import sys; sys.path.insert(0,'/home/claude/codi_real')
import audit9 as G, audit11 as U
q="He gets 5 pails every morning and 6 pails every afternoon. Each pail holds 5 liters."
occ=U.occurrences(q); rep=U.rep_index(occ); assert rep=={0:1,2:2}, rep
ex=[U.show(e,rep) for e in U.expressions(q,11.0)]; print(ex); assert '(5₁ + 6)' in ex and '(5₂ + 6)' in ex
ex55=[U.show(e,rep) for e in U.expressions(q,55.0)]; print(ex55[:6]); assert '((5₁ + 6) * 5₂)' in ex55 or '(5₂ * (5₁ + 6))' in ex55
# self-cancelling padding not generated
q2="Each box has 1 bag of 5 apples and 1 pear."
assert not any('(1₁ - 1₂)' in s or '(1₁ / 1₁)' in s for s in [U.show(e,U.rep_index(U.occurrences(q2))) for e in U.expressions(q2,5.0)])
assert all(not (t[0]=='op' and t[1] in '-/' and t[2]==t[3]) for e in U.expressions(q2,5.0) for t in [e])
# twins: one occurrence edited at a time
tw=U.make_twins(q); assert [(k,x2) for _,k,_,x2 in tw]==[(0,6.0),(0,7.0),(1,7.0),(1,8.0),(2,6.0),(2,7.0)]
assert tw[0][0].startswith("He gets 6 pails") and "holds 5 liters" in tw[0][0]
assert tw[4][0].endswith("holds 6 liters.") and tw[4][0].startswith("He gets 5 pails")
# operand coverage: 4/(2-1.5) with 1.5 edits uninformative must fail coverage even when tracked elsewhere
q3="4 times a week for 2 hours, one recipe per 1.5 hours"
E=('op','/',('q',4.0,0),('op','-',('q',2.0,1),('q',1.5,2)))
runs=[dict(k=k,x=x,x2=x2,nums=[None,None,{(0,5.0):10.0,(0,6.0):12.0,(1,3.0):4.0,(1,4.0):(16/6)}.get((k,x2),8.0),None,None,None]) for _,k,x,x2 in U.make_twins(q3)]
ch,inv=U.judge(E,8.0,[2],runs); t=U.tier_r(E,[2],ch,inv); print(t); assert t['tierR_a10'] and not t['covered'] and not t['tierR']
E2=('op','*',('q',2.0,1),('q',4.0,0)); runs2=[dict(r) for r in runs]
for r in runs2: r['nums']=[None,None,{0:{5.0:10.0,6.0:12.0},1:{3.0:12.0,4.0:16.0}}.get(r['k'],{}).get(r['x2'],8.0),None,None,None]
ch,inv=U.judge(E2,8.0,[2],runs2); t=U.tier_r(E2,[2],ch,inv); assert t['tierR'], t
D=U.constant_decoy(E2,ch); dch,dinv=U.judge(D,8.0,[2],runs2); assert not U.tier_r(D,[2],dch,dinv)['tierR']
assert U.fclass(('op','*',('q',5.0,0),('q',6.0,1)),3)!=U.fclass(('op','*',('q',5.0,2),('q',6.0,1)),3)
print('ALL PASS')
