"""Cross-language program repair across an initial 3 languages with real toolchains,
via the universal (generator, oracle) interface."""

# "All programming languages": the engine is language-agnostic because a bug's fix is an
# operator/constant edit that looks the same in any C-family language, and the oracle is just that
# language's toolchain. Here the verifier is trained on TWO languages and tested on a THIRD it has
# never seen, with real python / node / gcc as the oracles. Leave-one-language-out.
import subprocess, tempfile, os, re, numpy as np
from code_patcher import MLP

OPS = ['<=','>=','==','!=','&&','||','<','>','+','-','*','/','%']
TOKSET = set(OPS)
FAM = {'<':'c','<=':'c','>':'c','>=':'c','==':'c','!=':'c','+':'a','-':'a','*':'a','/':'a','%':'a','&&':'b','||':'b'}
ALT = {'c':['<','<=','>','>=','==','!='],'a':['+','-','*','/','%'],'b':['&&','||']}
VOCAB = OPS + ['k+1','k-1']; VI = {t:i for i,t in enumerate(VOCAB)}
def feat(frm, to):
    v = np.zeros(len(OPS) + len(VOCAB))
    if frm is not None: v[VI[frm]] = 1
    v[len(OPS) + VI[to]] = 1
    return v
TOKRE = re.compile('|'.join(re.escape(o) for o in sorted(OPS, key=len, reverse=True)))
INTRE = re.compile(r'\d+')

def mutate(src):
    out = []
    for m in TOKRE.finditer(src):
        tok = m.group(0)
        if tok not in FAM: continue
        for alt in ALT[FAM[tok]]:
            if alt != tok:
                out.append((src[:m.start()] + alt + src[m.end():], feat(tok, alt)))
    for m in INTRE.finditer(src):
        n = int(m.group(0))
        out.append((src[:m.start()] + str(n + 1) + src[m.end():], feat(None, 'k+1')))
        out.append((src[:m.start()] + str(n - 1) + src[m.end():], feat(None, 'k-1')))
    return out

# oracles ----------------------------------------------------------------------------------
WORK = tempfile.mkdtemp()
def ora_py(src, fname, calls):
    ns = {}
    try: exec(src, {}, ns); f = ns[fname]
    except Exception: return False
    for args, exp in calls:
        try:
            if f(*args) != exp: return False
        except Exception: return False
    return True
def ora_js(src, fname, calls):
    checks = ''.join(f'if({fname}({",".join(map(str,a))})!=={e})ok=0;' for a, e in calls)
    code = src + '\nlet ok=1;' + checks + 'console.log(ok?"PASS":"FAIL");'
    p = os.path.join(WORK, 'm.js'); open(p, 'w').write(code)
    try: r = subprocess.run(['node', p], capture_output=True, text=True, timeout=5)
    except Exception: return False
    return r.stdout.strip() == 'PASS'
def ora_c(src, fname, calls):
    checks = ''.join(f'if({fname}({",".join(map(str,a))})!={e})ok=0;' for a, e in calls)
    code = '#include <stdio.h>\n' + src + '\nint main(){int ok=1;' + checks + 'printf(ok?"PASS":"FAIL");return 0;}'
    c = os.path.join(WORK, 'm.c'); e = os.path.join(WORK, 'm.out'); open(c, 'w').write(code)
    try:
        if subprocess.run(['gcc', '-O0', '-w', c, '-o', e], capture_output=True, timeout=10).returncode != 0: return False
        r = subprocess.run([e], capture_output=True, text=True, timeout=5)
    except Exception: return False
    return r.stdout.strip() == 'PASS'
ORA = {'py': ora_py, 'js': ora_js, 'c': ora_c}

# the same 7 bugs, written in each language (one operator/constant off) --------------------
REF = {'maxi': lambda a,b: a if a>b else b, 'is_even': lambda n: 1 if n%2==0 else 0,
       'at_least': lambda x,t: 1 if x>=t else 0, 'tri': lambda n: n*(n+1)//2,
       'inc': lambda n: n+1, 'mod3': lambda n: 1 if n%3==0 else 0, 'ge0': lambda x: 1 if x>=0 else 0}
ARGS = {'maxi': [(a, b) for a in range(-4,5,2) for b in (-3,1,4)][:8],
        'is_even': [(n,) for n in range(-3,5)], 'at_least': [(x, t) for x in (-2,0,3) for t in (-1,0,2)][:8],
        'tri': [(n,) for n in range(0,8)], 'inc': [(n,) for n in range(-4,4)],
        'mod3': [(n,) for n in range(0,8)], 'ge0': [(x,) for x in range(-4,4)]}
SRC = {
 'py': {'maxi':'def maxi(a,b):\n    return a if a<b else b','is_even':'def is_even(n):\n    return 1 if n%2==1 else 0',
        'at_least':'def at_least(x,t):\n    return 1 if x>t else 0','tri':'def tri(n):\n    return n*(n-1)/2',
        'inc':'def inc(n):\n    return n-1','mod3':'def mod3(n):\n    return 1 if n%2==0 else 0','ge0':'def ge0(x):\n    return 1 if x>0 else 0'},
 'js': {'maxi':'function maxi(a,b){ return (a<b)?a:b; }','is_even':'function is_even(n){ return (n%2==1)?1:0; }',
        'at_least':'function at_least(x,t){ return (x>t)?1:0; }','tri':'function tri(n){ return n*(n-1)/2; }',
        'inc':'function inc(n){ return n-1; }','mod3':'function mod3(n){ return (n%2==0)?1:0; }','ge0':'function ge0(x){ return (x>0)?1:0; }'},
 'c':  {'maxi':'int maxi(int a,int b){ return (a<b)?a:b; }','is_even':'int is_even(int n){ return (n%2==1)?1:0; }',
        'at_least':'int at_least(int x,int t){ return (x>t)?1:0; }','tri':'int tri(int n){ return n*(n-1)/2; }',
        'inc':'int inc(int n){ return n-1; }','mod3':'int mod3(int n){ return (n%2==0)?1:0; }','ge0':'int ge0(int x){ return (x>0)?1:0; }'},
}
TASKNAMES = list(REF)

def build():
    data = {}  # lang -> list of (taskname, [(feat, pass_bool), ...])
    for lang in SRC:
        rows = []
        for name in TASKNAMES:
            calls = [(a, REF[name](*a)) for a in ARGS[name]]
            muts = mutate(SRC[lang][name])
            labeled = [(f, ORA[lang](ms, name, calls)) for (ms, f) in muts]
            rows.append((name, labeled))
        data[lang] = rows
        print(f'  labeled {lang}: {sum(len(r[1]) for r in rows)} candidate patches via real {lang} oracle', flush=True)
    return data

def runs_to_fix(order, labeled):
    for k, i in enumerate(order, 1):
        if labeled[i][1]: return k
    return len(labeled) + 1
def exp_random(labeled):
    N = len(labeled); K = sum(l[1] for l in labeled); return (N+1)/(K+1) if K else N+1

if __name__ == '__main__':
    print('Labeling all candidate patches with the real toolchains (one-time):')
    data = build()
    print('\n--- leave-one-LANGUAGE-out: verifier trained on two languages, tested on a third it has never seen ---')
    print(f'{"held-out language":>18s}{"fix found":>12s}{"runs to fix: random":>22s}{"verifier":>12s}')
    for held in SRC:
        X = np.array([f for lg in SRC if lg != held for (_, rows) in data[lg] for (f, _) in rows])
        y = np.array([1.0 if ok else 0.0 for lg in SRC if lg != held for (_, rows) in data[lg] for (_, ok) in rows])
        Vf = MLP(X.shape[1], 0); Vf.fit(X, y)
        vr, rr, found = [], [], []
        for (name, labeled) in data[held]:
            F = np.array([f for (f, _) in labeled]); pr, _ = Vf.p(F); order = list(np.argsort(-pr))
            vr.append(runs_to_fix(order, labeled)); rr.append(exp_random(labeled))
            found.append(1.0 if any(l[1] for l in labeled) else 0.0)
        print(f'{held:>18s}{np.mean(found):>12.0%}{np.mean(rr):>22.1f}{np.mean(vr):>12.1f}')
    print('\nSame engine, same operator-edit feature space. Only the oracle (python/node/gcc) differs per language.')
