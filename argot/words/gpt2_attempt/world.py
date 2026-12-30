"""A text world with no numbers in it. The state is a pair: the room Ann is in and the thing she carries. Used for training and scoring only."""
import random
ROOMS='kitchen hall attic cellar garden library bedroom tower'.split(); ITEMS='nothing key lamp book cup'.split()
DOOR={'north':{'kitchen':'hall','hall':'library','bedroom':'tower','cellar':'library'},'south':{'hall':'kitchen','library':'hall','tower':'bedroom'},'east':{'kitchen':'garden','library':'bedroom','attic':'tower'},'west':{'garden':'kitchen','bedroom':'library','tower':'attic'},'up':{'hall':'bedroom','bedroom':'attic','cellar':'kitchen','garden':'tower'},'down':{'bedroom':'hall','attic':'bedroom','kitchen':'cellar','hall':'cellar'}}
def move(d): return lambda s:(DOOR[d].get(s[0],s[0]),s[1])
def take(x): return lambda s:(s[0],x)
def gate(s): return ({'hall':'garden','garden':'hall'}.get(s[0],s[0]) if s[1]=='key' else s[0],s[1])
def swap(s): return (s[0],{'lamp':'book','book':'lamp'}.get(s[1],s[1]))
INS=[(' She goes north.',move('north')),(' She goes south.',move('south')),(' She goes east.',move('east')),(' She goes west.',move('west')),(' She goes up.',move('up')),(' She goes down.',move('down')),(' She takes a key.',take('key')),(' She takes a lamp.',take('lamp')),(' She takes a book.',take('book')),(' She takes a cup.',take('cup')),(' She drops it.',take('nothing')),(' She tries the gate.',gate),(' She visits the trader.',swap),(' She waits.',lambda s:s)]
Q=[' Where is Ann?',' What does Ann carry?']; NI=len(INS)
def start(s): return f'Ann is in the {s[0]} and carries {s[1]}.' if s[1]=='nothing' else f'Ann is in the {s[0]} and carries a {s[1]}.'
def text(s,ops,q): return start(s)+''.join(INS[i][0] for i in ops)+Q[q]
def trace(s,ops):
    o=[]
    for i in ops: s=INS[i][1](s); o.append(s)
    return o
def draw(r): return (r.choice(ROOMS),r.choice(ITEMS)),tuple(r.randrange(NI) for _ in range(3)),r.randrange(2)
def held(p): return hash((p[0],p[1]))%10==0 if False else (sum((ROOMS.index(p[0][0])+1)*7+(ITEMS.index(p[0][1])+1)*13+sum((i+1)*m for i,m in zip(p[1],(17,31,71))) for _ in (0,))%10==0)      # a tenth of all start+sequence combinations is never trained on
