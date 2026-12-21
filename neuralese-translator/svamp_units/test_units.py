import sys; sys.path.insert(0, '/home/claude/a17'); sys.path.insert(1, '/home/claude/codi_real')
import units as UN
q = "Jack received 10 emails and 12 letters in the morning. He then received 3 emails and 44 letters in the afternoon. How many more emails did Jack receive in the morning than in the afternoon?"
U = UN.units(q); Q = UN.qwords(q)
assert U[:4] == [('email', None), ('letter', None), ('email', None), ('letter', None)], U
assert UN.mismatch(('op', '+', ('q', 10.0, 0), ('q', 12.0, 1)), U, Q)[1] is True        # emails + letters
assert UN.mismatch(('op', '-', ('q', 10.0, 0), ('q', 3.0, 2)), U, Q)[1] is False         # emails - emails
assert UN.mismatch(('op', '*', ('q', 10.0, 0), ('q', 12.0, 1)), U, Q)[1] is False        # products change units
assert UN.mismatch(('op', '+', ('op', '*', ('q', 10.0, 0), ('q', 12.0, 1)), ('q', 3.0, 2)), U, Q)[1] is False  # unknown unit above *
assert UN.mismatch(('op', '-', ('op', '+', ('q', 10.0, 0), ('q', 12.0, 1)), ('q', 3.0, 2)), U, Q)[1] is True   # propagates
q2 = "Each basket of peaches has 19 red peaches and 4 green peaches. If there are 15 such baskets. How many peaches are in the baskets altogether?"
U2 = UN.units(q2); assert U2[0] == ('peach', None) and U2[1] == ('peach', None), U2          # adjective skipped
q3 = "Jerry had 7 books and 3 action figures on a shelf. How many more books than action figures were on his shelf?"
U3 = UN.units(q3); assert UN.mismatch(('op', '-', ('q', 7.0, 0), ('q', 3.0, 1)), U3, UN.qwords(q3))[1] is False   # comparison named in question
q4 = "Mary put in 6 cups of sugar and 14 cups of flour. How many cups of flour does she still need?"
U4 = UN.units(q4); assert U4[0] == ('cup', 'sugar') and UN.mismatch(('op', '+', ('q', 6.0, 0), ('q', 14.0, 1)), U4, UN.qwords(q4))[1] is True
q5 = "She bought 2 packs of cookie and 12 packs of cake. How many packs did she buy?"
U5 = UN.units(q5); assert UN.mismatch(('op', '+', ('q', 2.0, 0), ('q', 12.0, 1)), U5, UN.qwords(q5))[1] is False
print('ALL PASS')
