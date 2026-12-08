"""Patch representation/application helpers for the repair agent: turn a proposed edit
into a concrete diff against a source file and apply it."""

# A from-scratch code-patching agent. For each buggy function: enumerate candidate patches by
# AST mutation, let a learned verifier rank them, run the real test suite (the oracle) in that
# order, and return the first patch that turns the tests green. The verifier is trained by active
# probing so it spends the expensive oracle on the patches most likely to fix the bug.
import ast, numpy as np, sys

COMPARE = ['Lt','LtE','Gt','GtE','Eq','NotEq']
BINOP   = ['Add','Sub','Mult','Div','FloorDiv','Mod']
BOOLOP  = ['And','Or']
OPV = COMPARE + BINOP + BOOLOP + ['c+1','c-1']
OPI = {o:i for i,o in enumerate(OPV)}
NT = {'compare':0,'binop':1,'boolop':2,'const':3}
SAFE = {'len':len,'abs':abs,'range':range,'sum':sum}

def opname(o): return type(o).__name__

def sites(tree):
    S=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Compare) and len(n.ops)==1: S.append(('compare',n))
        elif isinstance(n,ast.BinOp): S.append(('binop',n))
        elif isinstance(n,ast.BoolOp): S.append(('boolop',n))
        elif isinstance(n,ast.Constant) and isinstance(n.value,int) and not isinstance(n.value,bool): S.append(('const',n))
    return S

def feat(nt, frm, to):
    v=np.zeros(4+len(OPV)*2)
    v[NT[nt]]=1
    if frm is not None: v[4+OPI[frm]]=1
    v[4+len(OPV)+OPI[to]]=1
    return v

def mutants(src):
    out=[]
    base=ast.parse(src); S=sites(base)
    for i,(kind,node) in enumerate(S):
        if kind=='compare':
            cur=opname(node.ops[0])
            for alt in COMPARE:
                if alt!=cur: out.append((apply(src,i,kind,alt), feat('compare',cur,alt)))
        elif kind=='binop':
            cur=opname(node.op)
            for alt in BINOP:
                if alt!=cur: out.append((apply(src,i,kind,alt), feat('binop',cur,alt)))
        elif kind=='boolop':
            cur=opname(node.op); alt=[o for o in BOOLOP if o!=cur][0]
            out.append((apply(src,i,kind,alt), feat('boolop',cur,alt)))
        elif kind=='const':
            out.append((apply(src,i,kind,'+1'), feat('const',None,'c+1')))
            out.append((apply(src,i,kind,'-1'), feat('const',None,'c-1')))
    return out

def apply(src,i,kind,alt):
    tree=ast.parse(src); S=sites(tree); _,node=S[i]
    if kind=='compare': node.ops[0]=getattr(ast,alt)()
    elif kind in ('binop','boolop'): node.op=getattr(ast,alt)()
    elif kind=='const': node.value = node.value + (1 if alt=='+1' else -1)
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)

def run_suite(msrc, fname, ref, inputs):
    ns={}
    try: exec(msrc, dict(SAFE), ns); f=ns[fname]
    except Exception: return False
    for a in inputs:
        try:
            if f(*a) != ref(*a): return False
        except Exception: return False
    return True

# ---------------- the buggy repo (each bug is one operator/constant off) ----------------
def T(name, src, ref, gen):
    rng=np.random.default_rng(hash(name)%99991); inp=[gen(rng) for _ in range(12)]
    return dict(name=name, src=src, fname=name, ref=ref, inputs=inp)
I=lambda rng: (int(rng.integers(-9,10)),)
II=lambda rng: (int(rng.integers(-9,10)), int(rng.integers(-9,10)))
N=lambda rng: (int(rng.integers(0,12)),)
BB=lambda rng: (bool(rng.integers(0,2)), bool(rng.integers(0,2)))
L=lambda rng: (list(range(int(rng.integers(0,5)))),)
TASKS=[
 T('maxi','def maxi(a,b):\n    return a if a < b else b', lambda a,b: a if a>b else b, II),
 T('mini','def mini(a,b):\n    return a if a > b else b', lambda a,b: a if a<b else b, II),
 T('is_even','def is_even(n):\n    return n % 2 == 1', lambda n: n%2==0, I),
 T('is_odd','def is_odd(n):\n    return n % 2 == 0', lambda n: n%2==1, I),
 T('at_least','def at_least(x,t):\n    return x > t', lambda x,t: x>=t, II),
 T('below','def below(x,t):\n    return x <= t', lambda x,t: x<t, II),
 T('tri','def tri(n):\n    return n * (n - 1) // 2', lambda n: n*(n+1)//2, N),
 T('square','def square(x):\n    return x + x', lambda x: x*x, I),
 T('avg','def avg(a,b):\n    return (a - b) // 2', lambda a,b: (a+b)//2, II),
 T('both','def both(p,q):\n    return p or q', lambda p,q: p and q, BB),
 T('inc','def inc(x):\n    return x - 1', lambda x: x+1, I),
 T('mod3','def mod3(n):\n    return n % 2 == 0', lambda n: n%3==0, N),
 T('ge0','def ge0(x):\n    return x > 0', lambda x: x>=0, I),
 T('nonempty','def nonempty(s):\n    return len(s) >= 0', lambda s: len(s)>0, L),
]
for t in TASKS:
    t['mutants']=[(m, f, run_suite(m, t['fname'], t['ref'], t['inputs'])) for m,f in mutants(t['src'])]

class MLP:
    def __init__(s,D,seed,nh=24):
        r=np.random.default_rng(seed); s.W1=r.normal(0,.3,(D,nh)); s.b1=np.zeros(nh); s.W2=r.normal(0,.3,(nh,1)); s.b2=np.zeros(1); s.st={}; s.t=0
    def p(s,X):
        a=X@s.W1+s.b1; a=np.maximum(a,0); return 1/(1+np.exp(-(a@s.W2+s.b2)))[:,0], a
    def fit(s,X,y,ep=300,lr=.02):
        y=y[:,None]
        for _ in range(ep):
            a=np.maximum(X@s.W1+s.b1,0); pr=1/(1+np.exp(-(a@s.W2+s.b2))); g=(pr-y)/len(X)
            gW2=a.T@g; gb2=g.sum(0); dh=(g@s.W2.T)*(a>0); gW1=X.T@dh; gb1=dh.sum(0); s.t+=1
            for P,gg,m,v in [(s.W1,gW1,'a','b'),(s.b1,gb1,'c','d'),(s.W2,gW2,'e','f'),(s.b2,gb2,'g','h')]:
                M=s.st.setdefault(m,np.zeros_like(P)); V=s.st.setdefault(v,np.zeros_like(P))
                M[:]=.9*M+.1*gg; V[:]=.999*V+.001*gg*gg
                P-=lr*(M/(1-.9**s.t))/(np.sqrt(V/(1-.999**s.t))+1e-8)

def runs_to_fix(order, muts):
    for k,i in enumerate(order,1):
        if muts[i][2]: return k
    return len(muts)+1

def expected_random(muts):
    N=len(muts); K=sum(m[2] for m in muts)
    return (N+1)/(K+1) if K else N+1

def evaluate(train_tasks, test_tasks, label_budget=None, strategy='all', seed=0):
    # build labeled pool from train tasks
    X=np.array([f for t in train_tasks for (_,f,_) in t['mutants']])
    y=np.array([1.0 if ok else 0.0 for t in train_tasks for (_,_,ok) in t['mutants']])
    idx=np.arange(len(X)); rng=np.random.default_rng(seed)
    if label_budget is not None:
        V=MLP(X.shape[1],seed); seed_n=min(40,len(X)); chosen=list(rng.choice(len(X),seed_n,replace=False))
        V.fit(X[chosen],y[chosen],ep=200)
        while len(chosen)<label_budget and len(chosen)<len(X):
            rest=[i for i in idx if i not in set(chosen)]
            if strategy=='active':
                pr,_=V.p(X[rest]); unc=-np.abs(pr-0.5); pick=[rest[j] for j in np.argsort(-unc)[:20]]
            else:
                pick=list(rng.choice(rest,min(20,len(rest)),replace=False))
            chosen+=pick; V.fit(X[chosen],y[chosen],ep=60)
    else:
        V=MLP(X.shape[1],seed); V.fit(X,y)
    vr=[]; rr=[]; top1=[]
    for t in test_tasks:
        muts=t['mutants']; F=np.array([f for (_,f,_) in muts])
        pr,_=V.p(F); order=list(np.argsort(-pr))
        vr.append(runs_to_fix(order,muts)); rr.append(expected_random(muts))
        top1.append(1.0 if muts[order[0]][2] else 0.0)
    return np.mean(vr), np.mean(rr), np.mean(top1)

if __name__=='__main__':
    nf=sum(sum(m[2] for m in t['mutants']) for t in TASKS)
    print(f'repo: {len(TASKS)} buggy functions, {sum(len(t["mutants"]) for t in TASKS)} candidate patches, {nf} of them actually fix their bug')
    folds=[]
    for seed in range(6):
        rng=np.random.default_rng(seed); perm=rng.permutation(len(TASKS))
        test=[TASKS[i] for i in perm[:5]]; train=[TASKS[i] for i in perm[5:]]
        folds.append(evaluate(train,test,seed=seed))
    vr=np.mean([f[0] for f in folds]); rr=np.mean([f[1] for f in folds]); t1=np.mean([f[2] for f in folds])
    print(f'\n--- verifier-ranked patching (6 random train/test splits, held-out bugs) ---')
    print(f'mean oracle (full-suite) runs to a fix:  random order {rr:.1f}   verifier order {vr:.1f}')
    print(f'verifier top-1 patch fixes the bug outright: {t1:.0%} of held-out bugs')
    print(f'\n--- active vs random probing to train the verifier (label budget 120) ---')
    for strat in ['random','active']:
        rs=[evaluate([TASKS[i] for i in np.random.default_rng(s).permutation(len(TASKS))[5:]],
                     [TASKS[i] for i in np.random.default_rng(s).permutation(len(TASKS))[:5]],
                     label_budget=120, strategy=strat, seed=s) for s in range(6)]
        print(f'  {strat:6s}: runs-to-fix {np.mean([r[0] for r in rs]):.1f}, top-1 fix {np.mean([r[2] for r in rs]):.0%}')
