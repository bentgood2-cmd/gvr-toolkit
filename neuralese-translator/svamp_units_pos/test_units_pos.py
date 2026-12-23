import sys; sys.path.insert(0, '/home/claude/a18')
import units_pos as UP
def U(q): return UP.units(q)
assert U("After a typhoon, 2 trees in Haley's backyard died. If she had grown 11 trees initially. How many trees survived?")[:2] == [('tree', None), ('tree', None)]
assert U("Matthew had 15 crackers. He still had 10 crackers left. How many crackers did each friend eat?")[:2] == [('cracker', None), ('cracker', None)]
assert U("There were 87 bird families living near the mountain. If 7 bird families flew away. How many bird families stayed?")[:2] == [('family', None), ('family', None)]
assert U("Dean is 4 feet taller than Ron. If Ron stands at 13 feet. How deep was the water?")[:2] == [('foot', None), ('foot', None)]
assert U("Each basket of peaches has 19 red peaches and 4 green peaches. How many peaches are in the baskets?")[:2] == [('peach', None), ('peach', None)]
u = U("Mary put in 6 cups of sugar and 14 cups of flour. How many cups of flour does she still need?")
assert u[:2] == [('cup', 'sugar'), ('cup', 'flour')], u
q = "Jack received 10 emails and 12 letters in the morning. How many more emails did Jack receive?"
assert UP.mismatch(('op', '+', ('q', 10.0, 0), ('q', 12.0, 1)), U(q), UP.qwords(q))[1] is True
q3 = "Jerry had 7 books and 3 action figures on a shelf. How many more books than action figures were on his shelf?"
assert UP.mismatch(('op', '-', ('q', 7.0, 0), ('q', 3.0, 1)), U(q3), UP.qwords(q3))[1] is False
print('ALL PASS')
