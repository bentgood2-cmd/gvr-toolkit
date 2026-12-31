"""A phrasebook: one answer settles a wording for good, whoever and wherever it is about."""
import re; import stories as W
def shape(t):                                      # the sentence with its people and rooms numbered in order of appearance -> (wording, people, rooms)
    who=[];rm=[]
    def f(m):
        x=m[0]
        if x in W.WHO:
            i=W.WHO.index(x); who.append(i) if i not in who else None; return f'<person {who.index(i)+1}>'
        i=W.ROOM.index(x); rm.append(i) if i not in rm else None; return f'<room {rm.index(i)+1}>'
    return re.sub('|'.join(rf'\b{re.escape(x)}\b' for x in W.WHO+W.ROOM),f,t),who,rm
def lift(p,who,rm):                                # a reading of one sentence -> a meaning of the wording; None if it speaks of anyone or anywhere the sentence does not
    try: return tuple(sorted((who.index(a),(t,rm.index(v) if t=='room' else who.index(v))) for a,(t,v) in p))
    except ValueError: return None
def put(m,who,rm): return tuple(sorted((who[a],(t,rm[v] if t=='room' else who[v])) for a,(t,v) in m))
