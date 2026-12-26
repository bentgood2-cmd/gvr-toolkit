import sys; sys.path.insert(0, '/home/claude/a19')
import units_lex as UL
def mm(q, E):
    return UL.mismatch(E, UL.units(q), UL.qwords(q), UL.qnouns(q))[1]
add = ('op', '+', ('q', 0, 0), ('q', 0, 1))
assert mm("Paige raised 7 goldfish and 12 catfish in the pond. How many fishes did she raise?", add) is False      # category
assert mm("In a school there are 315 girls and 309 boys. How many people are there in that school?", add) is False   # category
assert mm("Jack received 10 emails and 12 letters in the morning. How many more emails did Jack receive?", add) is True
assert mm("A cage had 24 snakes and 51 alligators. How many animals were hiding?", add) is False
assert mm("She bought 13 peaches and 7 apples. How many peaches did she buy?", add) is True                          # fruit not asked
assert mm("Mary put in 6 cups of sugar and 14 cups of flour. How many cups of flour does she still need?", add) is True
print('ALL PASS')
