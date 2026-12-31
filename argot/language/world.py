"""Three people, four rooms, eight kinds of sentence."""
import itertools,random
WHO=['Ann','Bob','Carl']; ROOM=['kitchen','garden','office','attic']; PR=['she','he','he']
SAY={'go':'{A} goes to the {R}.','not':'{A} does not go to the {R}.','send':'{A} sends {B} to the {R}.','follow':'{A} goes to where {B} is.','bring':'{A} brings {B} over to where {p} is.','swap':'{A} and {B} swap places.','stay':'{A} stays where {p} is.','away':'{A} calls {B} on the phone.'}
KINDS=list(SAY); ROLES=('A','B','C')
def text(i,say=SAY): k,a,b,r=i; return say[k].format(A=WHO[a],B=WHO[b] if b is not None else '',R=ROOM[r] if r is not None else '',p=PR[a])
def true(st,i):
    k,a,b,r=i; s=list(st)
    if k=='go': s[a]=r
    if k=='send': s[b]=r
    if k=='follow': s[a]=s[b]
    if k=='bring': s[b]=s[a]
    if k=='swap': s[a],s[b]=s[b],s[a]
    return tuple(s)
def roles(i):                                      # person -> role in the sentence
    k,a,b,r=i; return {p:('A' if p==a else 'B' if p==b else 'C') for p in range(3)}
def some(k,rng):
    a,b=rng.sample(range(3),2); return (k,a,b if '{B}' in SAY[k] else None,rng.randrange(4) if '{R}' in SAY[k] else None)
def opening(st): return ' '.join(f'{WHO[i]} is in the {ROOM[r]}.' for i,r in enumerate(st))
def ask(p): return f'\nQuestion: Where is {WHO[p]} now?\nAnswer: {WHO[p]} is in the'
def source(ans,st,i,p):                            # where could this answer have come from? (openings with three different rooms)
    k,a,b,r=i; o=[]
    if ans==st[p]: o.append('own room')
    if b is not None and p in(a,b) and ans==st[b if p==a else a]: o.append('partner\'s room')
    if r is not None and ans==r: o.append('named room')
    for q in range(3):
        if q not in (p,) and ans==st[q] and not(b is not None and p in(a,b) and q in(a,b)): o.append('someone else\'s room')
    return o[0] if o else 'room nobody mentioned'
