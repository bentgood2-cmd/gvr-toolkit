import sys, time; sys.path.insert(0,'/home/claude/codi_real')
import route as Rt, audit as A
q="Gary does laundry twice a week. Each load of laundry uses 20 gallons of water, and a gallon of water costs $0.15. How much does Gary spend on water for laundry in a year?"
steps=[('2*52',104.0),('20*0.15',3.0),('3*104',312.0)]
S=Rt.Scorer(q,steps); print('atoms',S.n_atoms,'A',S.A)
t=time.time()
# 614: 40 = 2*20 gallons/week is a valid route (40 * 52 * 0.15); note "twice" is not a question number, 2 is a reference literal
E=('op','*',('c',2.0),('q',20.0))
print('2°*20 valid', S.valid(E), round(time.time()-t,2),'s')
assert S.valid(E)
q2="John went to therapy for 6 weeks. Each week he went twice for 2 hours at a time. Sessions cost $125 per hour. How much?"
st2=[('2*2',4.0),('4*125',500.0),('500*6',3000.0)]
S2=Rt.Scorer(q2,st2)
# 'twice' and '2 hours' both enter the reference as the literal 2 and move together under substitution; with the reference's
# intermediates as atoms the completion is y * R2 / (b + b), R2 = 4 * 125 (without intermediates this case failed)
assert S2.valid(('op','*',('op','+',('q',6.0),('q',6.0)),('q',2.0)))
# wrong gloss: 6 + 125 = 131 cannot be completed with <= 3 more operands
# KNOWN PERMISSIVE CASE (documented, measured by the control): a wrong gloss 6 + 125 completes by distributed cancellation,
# (y * R2) - (125 * R2) = 6 * R2 = answer. The scorer cannot exclude every cancellation; its false-positive rate is measured on
# behaviourally refuted candidates instead.
assert S2.valid(('op','+',('q',6.0),('q',125.0))); print('known permissive case reproduced')
# the no-undo rule: when the answer is itself a proper part of the gloss (y = answer + junk), the gloss is not a route
q4="He has 7 apples and 3 pears. How many apples?"; st4=[('7*1',7.0)]
S4=Rt.Scorer(q4,st4); assert S4.A is not None
assert not S4.valid(('op','+',('q',7.0),('q',3.0))); print('undo rejected')
q3="Each of the 30 students sold lollipops that cost $0.8 each. Each student sold 10 lollipops. They bought them for $0.5 each. Profit?"
st3=[('0.8-0.5',0.3),('0.3*10',3.0),('3*30',90.0)]
S3=Rt.Scorer(q3,st3); assert S3.valid(('op','*',('op','*',('q',0.8),('q',30.0)),('q',10.0)))  # revenue 240 - 0.5*30*10
assert not S3.valid(('op','*',('c',24.0),('q',10.0))); print('constant-cancel gloss rejected')
print('ALL PASS')
