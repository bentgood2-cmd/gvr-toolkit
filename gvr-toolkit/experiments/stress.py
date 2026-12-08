"""Two-edit-bug stress test: bugs whose fix requires more than one change, to probe where
the single-edit mutation generator breaks down."""

# Stress test: bugs that need TWO simultaneous edits to fix. No single patch works, so the fixing
# patch is a rare 2-edit combination in a large pool. Can the verifier (trained leave-one-language-
# out) still rank it near the top? Features of a 2-edit patch = sum of its two single-edit features.
import re, numpy as np
from polyglot3 import feat, FAM, ALT, OPS, run_oracle, TOKRE, INTRE
from code_patcher import MLP

def edits(src):
    es=[]
    for m in TOKRE.finditer(src):
        tok=m.group(0)
        if tok=='-' and src[m.end():m.end()+1]=='>': continue
        if tok=='>' and src[m.start()-1:m.start()]=='-': continue
        if tok not in FAM: continue
        for alt in ALT[FAM[tok]]:
            if alt!=tok: es.append((m.start(),m.end(),alt,feat(tok,alt)))
    for m in INTRE.finditer(src):
        if (m.start()>0 and (src[m.start()-1].isalpha() or src[m.start()-1]=='$')) or (m.end()<len(src) and src[m.end()].isalpha()): continue
        n=int(m.group(0))
        es.append((m.start(),m.end(),str(n+1),feat(None,'k+1')))
        es.append((m.start(),m.end(),str(n-1),feat(None,'k-1')))
    return es

def apply_edits(src, chosen):
    for st,en,new,_ in sorted(chosen,key=lambda e:-e[0]):
        src=src[:st]+new+src[en:]
    return src

def candidates(src):
    es=edits(src); out=[]
    for e in es: out.append((apply_edits(src,[e]), e[3]))                      # 1-edit
    for i in range(len(es)):
        for j in range(i+1,len(es)):
            if es[i][1]<=es[j][0] or es[j][1]<=es[i][0]:                       # disjoint spans
                out.append((apply_edits(src,[es[i],es[j]]), es[i][3]+es[j][3]))# 2-edit (summed feats)
    return out

REF={'ev2':lambda n:1 if n%2==0 else 0,'ge2':lambda a,b:1 if a+b>=0 else 0,'mul2':lambda n:(n+1)*2}
ARGS={'ev2':[(n,) for n in range(0,8)],'ge2':[(a,b) for a in (-3,0,3) for b in (-2,1,4)][:7],'mul2':[(n,) for n in range(0,7)]}
TN=list(REF)
SRC={
'py':{'ev2':'def ev2(n):\n return 1 if n%3==1 else 0','ge2':'def ge2(a,b):\n return 1 if a-b>0 else 0','mul2':'def mul2(n):\n return (n-1)*3'},
'js':{'ev2':'function ev2(n){ return (n%3==1)?1:0; }','ge2':'function ge2(a,b){ return (a-b>0)?1:0; }','mul2':'function mul2(n){ return (n-1)*3; }'},
'ruby':{'ev2':'def ev2(n)\n n%3==1 ? 1 : 0\nend','ge2':'def ge2(a,b)\n a-b>0 ? 1 : 0\nend','mul2':'def mul2(n)\n (n-1)*3\nend'},
'php':{'ev2':'function ev2($n){ return ($n%3==1)?1:0; }','ge2':'function ge2($a,$b){ return ($a-$b>0)?1:0; }','mul2':'function mul2($n){ return ($n-1)*3; }'},
'perl':{'ev2':'sub ev2 { my($n)=@_; return $n%3==1 ? 1 : 0; }','ge2':'sub ge2 { my($a,$b)=@_; return $a-$b>0 ? 1 : 0; }','mul2':'sub mul2 { my($n)=@_; return ($n-1)*3; }'},
}
def build():
    data={}
    for lang in SRC:
        rows=[]
        for name in TN:
            calls=[(a,REF[name](*a)) for a in ARGS[name]]
            cs=candidates(SRC[lang][name])
            rows.append((name,[(f, run_oracle(lang,ms,name,calls)) for (ms,f) in cs]))
        data[lang]=rows
        tot=sum(len(l) for _,l in rows); fix=sum(1 for _,l in rows for _,o in l if o)
        print(f'  {lang:5s}: {tot:3d} candidate patches (1- and 2-edit), {fix} fix their 2-edit bug', flush=True)
    return data
def rtf(order,lab):
    for k,i in enumerate(order,1):
        if lab[i][1]: return k
    return len(lab)+1
def erand(lab):
    N=len(lab);K=sum(l[1] for l in lab);return (N+1)/(K+1) if K else N+1
if __name__=='__main__':
    print('STRESS: two-edit bugs (no single patch fixes them). Labeling with real oracles:')
    data=build()
    print('\n--- leave-one-language-out, two-edit bugs ---')
    print(f'{"held-out":>9s}{"fixable":>9s}{"random":>9s}{"verifier":>10s}')
    vs=[];rs=[]
    for held in SRC:
        X=np.array([f for lg in SRC if lg!=held for _,lab in data[lg] for f,_ in lab])
        y=np.array([1.0 if o else 0.0 for lg in SRC if lg!=held for _,lab in data[lg] for _,o in lab])
        Vf=MLP(X.shape[1],0); Vf.fit(X,y)
        vr=[];rr=[];fn=[]
        for name,lab in data[held]:
            F=np.array([f for f,_ in lab]); pr,_=Vf.p(F); order=list(np.argsort(-pr))
            vr.append(rtf(order,lab)); rr.append(erand(lab)); fn.append(1.0 if any(o for _,o in lab) else 0.0)
        vs.append(np.mean(vr)); rs.append(np.mean(rr))
        print(f'{held:>9s}{np.mean(fn):>9.0%}{np.mean(rr):>9.1f}{np.mean(vr):>10.1f}')
    print(f'{"MEAN":>9s}{"":>9s}{np.mean(rs):>9.1f}{np.mean(vs):>10.1f}')
