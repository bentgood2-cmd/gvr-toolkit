"""Problem text. An instruction is (op, x); wording varies and carries no meaning the extractor is told about."""
import random
OPS = ['+', '-', '*']; F = {'+': lambda v, x: v + x, '-': lambda v, x: v - x, '*': lambda v, x: v * x}
DEV = [dict(s='Sam has {a} marbles.', q=' How many marbles does Sam have now?', **{'+': [' He buys {x} more marbles.', ' He finds {x} more marbles.'], '-': [' He gives away {x} marbles.', ' He loses {x} marbles.'], '*': [' His marble collection then grows to {x} times its size.']})]
NEW = [dict(s='Lena starts with {a} stickers.', q=' How many stickers does Lena have in the end?', **{'+': [' Then she gets {x} more stickers.', ' Her aunt sends her {x} more stickers.'], '-': [' She uses {x} stickers.', ' She trades away {x} stickers.'], '*': [' Then her number of stickers becomes {x} times as large.']}),
       dict(s='There are {a} birds in a park.', q=' How many birds are in the park now?', **{'+': [' {x} more birds arrive.', ' Another {x} birds land.'], '-': [' {x} birds fly away.', ' Then {x} of the birds leave.'], '*': [' Then the number of birds is multiplied by {x}.']})]
def text(a, ops, r, W=DEV):
    w = r.choice(W); return w['s'].format(a=a) + ''.join(r.choice(w[o]).format(x=x) for o, x in ops) + w['q']
