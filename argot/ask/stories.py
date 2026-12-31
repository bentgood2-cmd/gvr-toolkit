"""Ordinary sentences, written many ways. FRAMES[split][kind]. The wordings of `test` share no main verb or key phrase with `dev` or with the examples in the prompt."""
import random
WHO=['Ann','Bob','Carl']; ROOM=['kitchen','garden','office','attic']
FRAMES={
'dev':{'go':['{A} walks into the {R}.','{A} heads over to the {R}.','{A} wanders off to the {R}.','Feeling restless, {A} leaves for the {R}.','{A} runs to the {R} to look for a pen.'],
'send':['{A} asks {B} to wait in the {R}, and {B} does.','{A} tells {B} to go to the {R}, so {B} goes.','{A} chases {B} into the {R}, then comes straight back.'],
'follow':['{A} goes to find {B} and stays there.','{A} walks over to {B}.','{A} goes to join {B}.'],
'bring':['{A} calls {B} over, and {B} comes.','{B} is invited over by {A} and arrives.','{A} shouts for {B}, who comes running to {A}.'],
'swap':['{A} and {B} trade rooms.','{A} takes {B}\'s place while {B} takes {A}\'s.'],
'none':['{A} thinks about going to the {R}.','{A} sends {B} a letter.','{A} remembers the {R} fondly.','{A} wants to visit the {R} but stays put.','{A} waves at {B} through the window.']},
'test':{'go':['{A} strolls to the {R}.','{A} hurries to the {R} without a word.','After a short pause, {A} makes for the {R}.','{A} slips away to the {R}.','{A} returns to work in the {R}.','{A} climbs the steps and enters the {R}.','Bored, {A} drifts towards the {R} and settles there.','{A} carries a chair to the {R} and sits down.'],
'send':['{B} is sent off to the {R} by {A}.','{A} persuades {B} to move to the {R}.','On {A}\'s advice, {B} relocates to the {R}.','{A} orders {B} out to the {R}, and {B} obeys.'],
'follow':['{A} seeks out {B} and keeps {B} company.','{A} catches up with {B} and sits beside {B}.','{A} pays {B} a visit and decides to remain.','{A} moves in next to {B}.'],
'bring':['{A} fetches {B} back to where {A} was.','{A} has {B} come and sit with {A}.','{B} accepts when {A} offers {B} a seat nearby.','{A} beckons, and {B} steps in to see {A}.'],
'swap':['{A} and {B} change places with each other.','{A} and {B} each move to the room the other was in.','{B} and {A} exchange rooms.'],
'none':['{A} dreams of the {R}.','{A} plans to tidy the {R} tomorrow.','{A} texts {B} a joke.','{A} almost goes to the {R}, then changes her mind.','{A} hears a noise from the {R} and ignores it.','{A} argues with {B} over the radio.','{A} hums a song.','{A} refuses to set foot in the {R}.']}}
FRAMES['test17']={'go':['{A} tiptoes to the {R}.','{A} storms off to the {R}.','Late in the afternoon, {A} finds a spot in the {R}.','{A} rushes to the {R} with a bucket.','{A} is called away to the {R} and goes at once.','{A} grabs a coat and heads for the {R}.','{A} ends up in the {R}.','{A} retreats to the {R} for some peace.'],
'send':['{A} drives {B} away to the {R}.','{A} convinces {B} to spend the evening in the {R}.','{B} gets sent to the {R} because of {A}.','{A} points to the {R}, and {B} goes there.','{A} drops {B} off in the {R} and returns.'],
'follow':['{A} tracks down {B} and stays.','{A} comes to see {B} and does not leave.','{A} squeezes in beside {B}.','{A} hurries to be with {B}.'],
'bring':['{B} is summoned by {A} and comes.','{B} answers when {A} calls, and walks over to {A}.','{A} gets {B} to come and help.','{A} drags {B} back to {A}\'s side.'],
'swap':['{A} and {B} trade spots.','{A} goes where {B} was, and {B} goes where {A} was.','{A} switches rooms with {B}.'],
'none':['{A} reads a book about the {R}.','{A} asks whether the {R} is free.','{A} winks at {B}.','{A} nearly walks into the {R} but turns back.','{A} writes to {B}.','{A} says the {R} needs painting.','{A} laughs out loud.','{A} would rather not go to the {R}.','{A} listens to {B} singing far away.']}
FRAMES['test18']={'go':['{A} saunters over to the {R}.','{A} dashes to the {R} to shut a window.','{A} sneaks into the {R}.','With a sigh, {A} trudges to the {R}.','{A} has gone to the {R}.','{A} pops into the {R} and lingers there.','{A} returns to the {R}.','{A} takes a seat in the {R}.','{A} finally reaches the {R}.'],
'send':['{A} leaves {B} in the {R} and comes back.','{A} makes {B} go to the {R}.','{A} has {B} wait in the {R}.','At {A}\'s request, {B} goes to the {R}.','{A} shows {B} the way to the {R} but does not go along, and {B} goes.','{B} is told by {A} to stand in the {R}, and does so.'],
'follow':['{A} goes to {B}.','{A} drops in on {B} and stays for tea.','{A} runs to {B}\'s side.','{A} settles down next to {B}.','{A} looks for {B}, finds {B}, and stays with {B}.'],
'bring':['{A} asks {B} to come over, and {B} does.','{B} comes when {A} whistles.','{A} pulls {B} in to sit beside {A}.','{A} waits while {B} makes the trip over to {A}.','{B} is brought to {A}.'],
'swap':['{A} and {B} swap spots.','{A} takes over {B}\'s room and {B} takes over {A}\'s.','{B} and {A} have exchanged places.','{A} and {B} cross paths, each going to where the other had been.'],
'none':['{A} used to work in the {R}.','{A} sets off for the {R} but gives up halfway and comes back.','{A} describes the {R} to {B}.','{A} locks the door of the {R} from afar.','{A} misses {B}.','{A} hopes to see the {R} one day.','{A} offers to go to the {R}, but nobody lets {A}.','{A} sneezes.','{A} remembers meeting {B} in the {R}.']}
def effect(k,a,b,r):                               # Argot's small language: a list of (person, room index) or (person, other person)
    return {'go':[(a,('room',r))],'send':[(b,('room',r))],'follow':[(a,('at',b))],'bring':[(b,('at',a))],'swap':[(a,('at',b)),(b,('at',a))],'none':[]}[k]
def run(st,e): s=list(st); [s.__setitem__(p,v if t=='room' else st[v]) for p,(t,v) in e]; return tuple(s)
def write(e): return '; '.join(f'{WHO[p]} -> '+(f'the {ROOM[v]}' if t=='room' else f'where {WHO[v]} was') for p,(t,v) in e) or 'nobody moves'
def parse(s):
    o=[]
    for c in s.strip().split('\n')[0].split(';'):
        if '->' not in c: continue
        l,r=[x.strip(' .') for x in c.split('->',1)]
        if l not in WHO: continue
        p=WHO.index(l); rm=[i for i,x in enumerate(ROOM) if r in(f'the {x}',x)]; pe=[i for i,x in enumerate(WHO) if r in(f'where {x} was',f'where {x} is')]
        if rm: o.append((p,('room',rm[0])))
        elif pe: o.append((p,('at',pe[0])))
    return o
def sentence(rng,split,kinds=('go','send','follow','bring','swap','none')):
    k=rng.choice(kinds); a,b=rng.sample(range(3),2); r=rng.randrange(4); f=rng.choice(FRAMES[split][k]); return f.format(A=WHO[a],B=WHO[b],R=ROOM[r]),effect(k,a,b,r),k,f
# the only teaching: twelve worked examples, in wordings used nowhere else
EX=[('go',0,None,2,'{A} goes to the {R}.'),('swap',1,2,None,'{A} and {B} swap places.'),('none',2,None,0,'{A} does not go to the {R}.'),('follow',0,1,None,'{A} goes to where {B} is.'),('send',2,0,3,'{A} sends {B} to the {R}.'),('none',1,0,None,'{A} calls {B} on the phone.'),('bring',0,2,None,'{A} brings {B} over.'),('go',1,None,1,'{A} moves to the {R}.'),('none',0,None,3,'{A} looks at the {R} and stays where she is.'),('follow',2,0,None,'{A} joins {B}.'),('swap',0,2,None,'{A} and {B} swap rooms.'),('send',1,2,0,'{A} takes {B} to the {R} and comes back alone.')]
def shots(): return [(f.format(A=WHO[a],B=WHO[b] if b is not None else '',R=ROOM[r] if r is not None else ''),effect(k,a,b,r)) for k,a,b,r,f in EX]
