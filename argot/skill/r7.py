"""usage: r7.py SEED N OUT [full]. Random programs -> Argot compiler -> weights, all at once, in one layer."""
from skill import *; import pickle, math; from xc4 import refine, entry, Compiler, INSTR, ADD, sent, routes; from score import gold, wil, TF
SEED,N,OUT,FULL=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],len(sys.argv)>4 and sys.argv[4]=='full'; R=Rig(); r=random.Random(SEED); L=int(sys.argv[5]) if len(sys.argv)>5 else 1
X=pickle.load(open('../multi/r4_codi.pkl','rb')); D=refine(X,say=lambda*a:0); E=entry(X,D); C=Compiler(D,2)
seen={t for x,_ in gsm('train') for t in R.T(x)}; dec=[R.M.tok.decode([t]) for t in range(50257)]
frag=[t for t in range(50257) if t not in seen and dec[t].isascii() and dec[t].isalpha() and dec[t].islower() and 3<=len(dec[t])<=6]; head=[t for t in range(50257) if t not in seen and dec[t].startswith(' ') and dec[t][1:].isascii() and dec[t][1:].isalpha() and dec[t][1:].islower() and 3<=len(dec[t])<=6]
used=set()
def coin(n):
    """A made-up word of n fragments that ordinary problems never use and no earlier word used. Long ones are split into several words."""
    while 1:
        o=[]; 
        while len(o)<n: o.append(r.choice([t for t in r.sample(head if len(o)%4==0 else frag,40) if t not in used and t not in o]))
        w=''.join(dec[t] for t in o)
        if R.T(' He does a'+w)[-n:]==o: used.update(o); return w
def program(kind):
    """An 8-step program (kind 1: compiles to one sentence, 2: to two) or a doubling program (3: '*2' somewhere, compiles to two)."""
    while 1:
        ops=[r.choice([i for i in range(ADD) if INSTR[i][1]<=9]) for _ in range(8)]
        if kind==3: ops=[INSTR.index((2,2))]+[r.randrange(1,8)]
        k,rest=C.fold(ops,E[r.randint(18,28)])
        if rest or len(k)!=(1 if kind==1 else 2): continue
        if kind==2 and not 20<abs(sum((x if t==0 else -x) for t,x in (INSTR[i] for i in k)))<=26: continue     # a net effect no single sentence can say, small enough to test
        if kind==1 and k[0]>=ADD: continue
        return ops,list(k)
lib=[dict(ops=o,k=k) for o,k in [program(1) for _ in range(5)]+[program(2),program(2),program(3)]]
for s in lib: s['n']=len(R.T(''.join(sent(i) for i in s['k'])[:-1])); s['word']=coin(s['n'])
H=lambda w: f' He does a{w}.'; GUARD=['Sam has 20 marbles.'+H(w) for w in (' dance',' puzzle',' somersault',' crossword')]; PR=('',' He buys 4 more marbles.',' He loses 3 marbles.'); st=[r.randint(8,35) for _ in range(8)]
f=lambda s: functools.partial(gold,ops=s['ops']); J=dict(library=[dict(word=s['word'].strip(),program=[('+-*'[INSTR[i][0]])+str(INSTR[i][1]) for i in s['ops']],compiled=[('+-*'[INSTR[i][0]])+str(INSTR[i][1]) for i in s['k']],compiler_right=float(np.mean([gold(a,s['ops'])==gold(a,s['k']) for a in range(1,61)]))) for s in lib])
OM=('Omar has saved {a} dollars.',' How many dollars does Omar have now?')
def many(pairs,n,rr):
    P=[]
    while len(P)<n:
        a=rr.randint(8,30); s,t=rr.sample(pairs,2); u=gold(a,s['ops']); v=gold(u,t['ops'])
        if 0<u<=60 and 0<v<=99: P.append((SAM[0].format(a=a)+H(s['word'])+H(t['word'])+SAM[1],v))
    x=R.M.go([p for p,_ in P])[1]; return wil((x==np.array([v for _,v in P])).sum(),n)
def ev(name=lambda s:H(s['word'])):
    return {s['word'].strip():[R.score(name(s),f(s),N,random.Random(SEED+q)),R.score(name(s),f(s),N,random.Random(SEED+50+q),True)] for q,s in enumerate(lib)}
G=gsm('test') if FULL else R.val; g=np.array([v for _,v in G]); written=ev(lambda s:''.join(sent(i) for i in s['k'])); m0=R.M.go([x for x,_ in G])[1]
def pairs_of(s):
    donor=''.join(sent(i) for i in s['k'])[:-1]; h=H(s['word'])[:-1]; K=[]
    for p in PR:
        kh,rh=R.seg(p,h,L,st); _,rd=R.seg(p,donor,L,st); K+=[(kh[-j],rd[-j]-rh[-j]) for j in range(1,s['n']+1)]
    return K
J['attempts']=[]; W=None
for t in range(4):                                                     # generate, verify, repair: skills that fail their check get a new word
    if W is not None: R.add(L,W,-1.)
    W=R.solve(L,[e for s in lib for e in pairs_of(s)],GUARD); R.add(L,W); chk=[R.score(H(s['word']),f(s),24,random.Random(1000*SEED+q+t)) for q,s in enumerate(lib)]; J['attempts'].append(chk); print('check',t,chk,flush=True); bad=[s for s,c in zip(lib,chk) if c<.9]
    if not bad or t==3: break
    for s in bad: s['word']=coin(s['n'])
after=ev(); m1=None
J['two_words_in_one_problem']=many(lib[:5],3*N,random.Random(SEED+7)); m1=R.M.go([x for x,_ in G])[1]
R.add(L,W,-1.); before=ev(); R.add(L,W)
for i,(q,s) in enumerate(zip(J['library'],lib)): w=s['word'].strip(); q['word']=w; q['before'],q['after'],q['written_out']=before[w],after[w],list(written.values())[i]
J['ordinary_word_runs_a_program']=[max(R.score(H(w),f(s),N,random.Random(SEED+9)) for s in lib) for w in (' dance',' handstand',' magic trick')]
J['maths']=dict(n=len(g),before=int((m0==g).sum()),after=int((m1==g).sum()),changed=int((m0!=m1).sum()),fixed=int(((m0!=g)&(m1==g)).sum()),broken=int(((m0==g)&(m1!=g)).sum())); J['size']=float(W.norm()/R.M.m.transformer.h[L].mlp.c_proj.weight.norm()); json.dump(J,open(OUT,'w'),indent=1); torch.save(dict(layer=L,dW=W),OUT.replace('.json','.pt'))
for q in J['library']: print(q)
print({k:v for k,v in J.items() if k!='library'})
