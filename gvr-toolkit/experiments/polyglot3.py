"""Cross-language repair across 13 languages with leave-one-language-out verifier
transfer: edit-type features do NOT reliably transfer across diverse bugs (honest negative)."""

# Thirteen languages, one engine. The verifier is trained on nine languages and tested on the tenth it
# has never seen; each language's real toolchain (python/node/gcc/g++/go/rustc/javac/ruby/php/perl)
# is the oracle. Leave-one-language-out.
import subprocess, os, re, tempfile, numpy as np
from code_patcher import MLP

OPS = ['<=','>=','==','!=','<','>','+','-','*','/','%']
FAM = {'<':'c','<=':'c','>':'c','>=':'c','==':'c','!=':'c','+':'a','-':'a','*':'a','/':'a','%':'a'}
ALT = {'c':['<','<=','>','>=','==','!='],'a':['+','-','*','/','%']}
VOCAB = OPS + ['k+1','k-1']; VI = {t:i for i,t in enumerate(VOCAB)}
def feat(frm,to):
    v=np.zeros(len(OPS)+len(VOCAB))
    if frm is not None: v[VI[frm]]=1
    v[len(OPS)+VI[to]]=1; return v
TOKRE=re.compile('|'.join(re.escape(o) for o in sorted(OPS,key=len,reverse=True)))
INTRE=re.compile(r'\d+')
def mutate(src):
    out=[]
    for m in TOKRE.finditer(src):
        tok=m.group(0)
        if tok=='-' and src[m.end():m.end()+1]=='>': continue
        if tok=='>' and src[m.start()-1:m.start()]=='-': continue
        if tok not in FAM: continue
        for alt in ALT[FAM[tok]]:
            if alt!=tok: out.append((src[:m.start()]+alt+src[m.end():], feat(tok,alt)))
    for m in INTRE.finditer(src):
        if (m.start()>0 and (src[m.start()-1].isalpha() or src[m.start()-1]=='$')) or (m.end()<len(src) and src[m.end()].isalpha()): continue
        n=int(m.group(0))
        out.append((src[:m.start()]+str(n+1)+src[m.end():], feat(None,'k+1')))
        out.append((src[:m.start()]+str(n-1)+src[m.end():], feat(None,'k-1')))
    return out

REF={'maxi':lambda a,b:a if a>b else b,'is_even':lambda n:1 if n%2==0 else 0,
     'at_least':lambda x,t:1 if x>=t else 0,'tri':lambda n:n*(n+1)//2,'inc':lambda n:n+1,
     'mod3':lambda n:1 if n%3==0 else 0,'ge0':lambda x:1 if x>=0 else 0}
ARGS={'maxi':[(3,5),(5,3),(-2,4),(0,0),(7,2)],'is_even':[(0,),(1,),(4,),(-3,),(10,)],
      'at_least':[(3,3),(2,5),(5,2),(-1,0),(0,-1)],'tri':[(0,),(1,),(4,),(6,),(9,)],
      'inc':[(0,),(5,),(-3,),(9,),(-1,)],'mod3':[(0,),(3,),(4,),(9,),(7,)],'ge0':[(0,),(5,),(-2,),(-7,),(3,)]}
T=list(REF)
SRC={
'py':{'maxi':'def maxi(a,b):\n return a if a<b else b','is_even':'def is_even(n):\n return 1 if n%2==1 else 0','at_least':'def at_least(x,t):\n return 1 if x>t else 0','tri':'def tri(n):\n return n*(n-1)/2','inc':'def inc(n):\n return n-1','mod3':'def mod3(n):\n return 1 if n%2==0 else 0','ge0':'def ge0(x):\n return 1 if x>0 else 0'},
'js':{'maxi':'function maxi(a,b){ return (a<b)?a:b; }','is_even':'function is_even(n){ return (n%2==1)?1:0; }','at_least':'function at_least(x,t){ return (x>t)?1:0; }','tri':'function tri(n){ return n*(n-1)/2; }','inc':'function inc(n){ return n-1; }','mod3':'function mod3(n){ return (n%2==0)?1:0; }','ge0':'function ge0(x){ return (x>0)?1:0; }'},
'c':{'maxi':'int maxi(int a,int b){ return (a<b)?a:b; }','is_even':'int is_even(int n){ return (n%2==1)?1:0; }','at_least':'int at_least(int x,int t){ return (x>t)?1:0; }','tri':'int tri(int n){ return n*(n-1)/2; }','inc':'int inc(int n){ return n-1; }','mod3':'int mod3(int n){ return (n%2==0)?1:0; }','ge0':'int ge0(int x){ return (x>0)?1:0; }'},
'cpp':{'maxi':'int maxi(int a,int b){ return (a<b)?a:b; }','is_even':'int is_even(int n){ return (n%2==1)?1:0; }','at_least':'int at_least(int x,int t){ return (x>t)?1:0; }','tri':'int tri(int n){ return n*(n-1)/2; }','inc':'int inc(int n){ return n-1; }','mod3':'int mod3(int n){ return (n%2==0)?1:0; }','ge0':'int ge0(int x){ return (x>0)?1:0; }'},
'go':{'maxi':'func maxi(a int,b int) int { if a<b { return a }; return b }','is_even':'func is_even(n int) int { if n%2==1 { return 1 }; return 0 }','at_least':'func at_least(x int,t int) int { if x>t { return 1 }; return 0 }','tri':'func tri(n int) int { return n*(n-1)/2 }','inc':'func inc(n int) int { return n-1 }','mod3':'func mod3(n int) int { if n%2==0 { return 1 }; return 0 }','ge0':'func ge0(x int) int { if x>0 { return 1 }; return 0 }'},
'rust':{'maxi':'fn maxi(a:i64,b:i64)->i64 { if a<b {a} else {b} }','is_even':'fn is_even(n:i64)->i64 { if n%2==1 {1} else {0} }','at_least':'fn at_least(x:i64,t:i64)->i64 { if x>t {1} else {0} }','tri':'fn tri(n:i64)->i64 { n*(n-1)/2 }','inc':'fn inc(n:i64)->i64 { n-1 }','mod3':'fn mod3(n:i64)->i64 { if n%2==0 {1} else {0} }','ge0':'fn ge0(x:i64)->i64 { if x>0 {1} else {0} }'},
'java':{'maxi':'static int maxi(int a,int b){ return (a<b)?a:b; }','is_even':'static int is_even(int n){ return (n%2==1)?1:0; }','at_least':'static int at_least(int x,int t){ return (x>t)?1:0; }','tri':'static int tri(int n){ return n*(n-1)/2; }','inc':'static int inc(int n){ return n-1; }','mod3':'static int mod3(int n){ return (n%2==0)?1:0; }','ge0':'static int ge0(int x){ return (x>0)?1:0; }'},
'ruby':{'maxi':'def maxi(a,b)\n a<b ? a : b\nend','is_even':'def is_even(n)\n n%2==1 ? 1 : 0\nend','at_least':'def at_least(x,t)\n x>t ? 1 : 0\nend','tri':'def tri(n)\n n*(n-1)/2\nend','inc':'def inc(n)\n n-1\nend','mod3':'def mod3(n)\n n%2==0 ? 1 : 0\nend','ge0':'def ge0(x)\n x>0 ? 1 : 0\nend'},
'php':{'maxi':'function maxi($a,$b){ return ($a<$b)?$a:$b; }','is_even':'function is_even($n){ return ($n%2==1)?1:0; }','at_least':'function at_least($x,$t){ return ($x>$t)?1:0; }','tri':'function tri($n){ return $n*($n-1)/2; }','inc':'function inc($n){ return $n-1; }','mod3':'function mod3($n){ return ($n%2==0)?1:0; }','ge0':'function ge0($x){ return ($x>0)?1:0; }'},
'perl':{'maxi':'sub maxi { my($a,$b)=@_; return $a<$b ? $a : $b; }','is_even':'sub is_even { my($n)=@_; return $n%2==1 ? 1 : 0; }','at_least':'sub at_least { my($x,$t)=@_; return $x>$t ? 1 : 0; }','tri':'sub tri { my($n)=@_; return $n*($n-1)/2; }','inc':'sub inc { my($n)=@_; return $n-1; }','mod3':'sub mod3 { my($n)=@_; return $n%2==0 ? 1 : 0; }','ge0':'sub ge0 { my($x)=@_; return $x>0 ? 1 : 0; }'},
'ts':{'maxi':'function maxi(a:number,b:number):number{ return (a<b)?a:b; }','is_even':'function is_even(n:number):number{ return (n%2==1)?1:0; }','at_least':'function at_least(x:number,t:number):number{ return (x>t)?1:0; }','tri':'function tri(n:number):number{ return n*(n-1)/2; }','inc':'function inc(n:number):number{ return n-1; }','mod3':'function mod3(n:number):number{ return (n%2==0)?1:0; }','ge0':'function ge0(x:number):number{ return (x>0)?1:0; }'},
'awk':{'maxi':'function maxi(a,b){ return (a<b)?a:b }','is_even':'function is_even(n){ return (n%2==1)?1:0 }','at_least':'function at_least(x,t){ return (x>t)?1:0 }','tri':'function tri(n){ return n*(n-1)/2 }','inc':'function inc(n){ return n-1 }','mod3':'function mod3(n){ return (n%2==0)?1:0 }','ge0':'function ge0(x){ return (x>0)?1:0 }'},
'bash':{'maxi':'maxi(){ echo $(( $1<$2 ? $1 : $2 )); }','is_even':'is_even(){ echo $(( $1%2==1 ? 1 : 0 )); }','at_least':'at_least(){ echo $(( $1>$2 ? 1 : 0 )); }','tri':'tri(){ echo $(( $1*($1-1)/2 )); }','inc':'inc(){ echo $(( $1-1 )); }','mod3':'mod3(){ echo $(( $1%2==0 ? 1 : 0 )); }','ge0':'ge0(){ echo $(( $1>0 ? 1 : 0 )); }'},
}
W=tempfile.mkdtemp()
def sh(cmd, **kw):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=15, cwd=W, **kw)
    except Exception: return None
def call(fn,a): return f'{fn}(' + ','.join(str(x) for x in a) + ')'
def run_oracle(lang, src, fn, calls):
    if lang=='py':
        ns={}
        try: exec(src,{},ns); f=ns[fn]
        except Exception: return False
        for a,e in calls:
            try:
                if f(*a)!=e: return False
            except Exception: return False
        return True
    if lang=='js':
        code=src+'\nlet ok=1;'+''.join(f'if({call(fn,a)}!=={e})ok=0;' for a,e in calls)+'console.log(ok?"PASS":"FAIL");'
        open(W+'/m.js','w').write(code); r=sh(['node','m.js']); return bool(r) and r.stdout.strip()=='PASS'
    if lang in ('c','cpp'):
        inc='#include <stdio.h>\n'; checks=''.join(f'if({call(fn,a)}!={e})ok=0;' for a,e in calls)
        code=inc+src+'\nint main(){int ok=1;'+checks+'printf(ok?"PASS":"FAIL");return 0;}'
        ext='c' if lang=='c' else 'cpp'; comp='gcc' if lang=='c' else 'g++'
        open(f'{W}/m.{ext}','w').write(code)
        if not (c:=sh([comp,'-O0','-w',f'm.{ext}','-o','mexe'])) or c.returncode!=0: return False
        r=sh(['./mexe']); return bool(r) and r.stdout.strip()=='PASS'
    if lang=='go':
        checks=''.join(f'if {call(fn,a)}!={e} {{ok=0}};' for a,e in calls)
        code='package main\nimport "fmt"\n'+src+'\nfunc main(){ok:=1;'+checks+'if ok==1{fmt.Print("PASS")}else{fmt.Print("FAIL")}}'
        open(W+'/m.go','w').write(code); r=sh(['go','run','m.go'],env={**os.environ,'GOCACHE':W+'/gc','GOFLAGS':'-mod=mod'})
        return bool(r) and r.stdout.strip()=='PASS'
    if lang=='rust':
        checks=''.join(f'if {call(fn,a)}!={e} {{ok=0;}}' for a,e in calls)
        code=src+'\nfn main(){let mut ok=1;'+checks+'print!("{}",if ok==1{"PASS"}else{"FAIL"});}'
        open(W+'/m.rs','w').write(code)
        if not (c:=sh(['rustc','-O','m.rs','-o','rexe'])) or c.returncode!=0: return False
        r=sh(['./rexe']); return bool(r) and r.stdout.strip()=='PASS'
    if lang=='java':
        checks=''.join(f'if({call(fn,a)}!={e})ok=0;' for a,e in calls)
        code='public class Main{'+src+'public static void main(String[] z){int ok=1;'+checks+'System.out.print(ok==1?"PASS":"FAIL");}}'
        open(W+'/Main.java','w').write(code)
        if not (c:=sh(['javac','Main.java'])) or c.returncode!=0: return False
        r=sh(['java','Main']); return bool(r) and r.stdout.strip()=='PASS'
    if lang=='ruby':
        code=src+'\nok=1\n'+''.join(f'ok=0 if {call(fn,a)}!={e}\n' for a,e in calls)+'print(ok==1 ? "PASS":"FAIL")'
        open(W+'/m.rb','w').write(code); r=sh(['ruby','m.rb']); return bool(r) and r.stdout.strip()=='PASS'
    if lang=='php':
        checks=''.join(f'if({call(fn,a)}!={e})$ok=0;' for a,e in calls)
        code='<?php '+src+'$ok=1;'+checks+'echo $ok?"PASS":"FAIL";'
        open(W+'/m.php','w').write(code); r=sh(['php','m.php']); return bool(r) and r.stdout.strip()=='PASS'
    if lang=='perl':
        checks=''.join(f'$ok=0 if {call(fn,a)}!={e};' for a,e in calls)
        code=src+'\nmy $ok=1;'+checks+'print $ok?"PASS":"FAIL";'
        open(W+'/m.pl','w').write(code); r=sh(['perl','m.pl']); return bool(r) and r.stdout.strip()=='PASS'
    if lang=='ts':
        code=src+'\nlet ok=1;'+''.join(f'if({call(fn,a)}!=={e})ok=0;' for a,e in calls)+'console.log(ok?"PASS":"FAIL");'
        open(W+'/m.ts','w').write(code); r=sh(['bun','run','m.ts']); return bool(r) and r.stdout.strip()=='PASS'
    if lang=='awk':
        code=src+'\nBEGIN{ ok=1; '+''.join(f'if({call(fn,a)}!={e})ok=0; ' for a,e in calls)+'printf (ok?"PASS":"FAIL") }'
        open(W+'/m.awk','w').write(code); r=sh(['awk','-f','m.awk']); return bool(r) and r.stdout.strip()=='PASS'
    if lang=='bash':
        checks=''.join(f'[ "$({fn} '+' '.join(str(x) for x in a)+f')" -ne {e} ] && ok=0\n' for a,e in calls)
        code=src+'\nok=1\n'+checks+'[ $ok -eq 1 ] && printf PASS || printf FAIL'
        open(W+'/m.sh','w').write(code); r=sh(['bash','m.sh']); return bool(r) and r.stdout.strip()=='PASS'
    return False

def build():
    data={}
    for lang in SRC:
        rows=[]
        for name in T:
            calls=[(a,REF[name](*a)) for a in ARGS[name]]
            rows.append((name,[(f, run_oracle(lang,ms,name,calls)) for (ms,f) in mutate(SRC[lang][name])]))
        data[lang]=rows
        nfix=sum(1 for _,lab in rows for _,ok in lab if ok)
        print(f'  {lang:5s}: {sum(len(l) for _,l in rows):3d} patches, {nfix} fix their bug (real {lang} oracle)', flush=True)
    return data

def rtf(order,lab):
    for k,i in enumerate(order,1):
        if lab[i][1]: return k
    return len(lab)+1
def erand(lab):
    N=len(lab);K=sum(l[1] for l in lab);return (N+1)/(K+1) if K else N+1

if __name__=='__main__':
    print('Labeling every candidate patch with the real toolchains:')
    data=build()
    print('\n--- leave-one-LANGUAGE-out: train verifier on 9 languages, test on the 10th (never seen) ---')
    print(f'{"held-out":>9s}{"bug fixable":>13s}{"random order":>14s}{"verifier order":>16s}')
    vrs=[];rrs=[]
    for held in SRC:
        X=np.array([f for lg in SRC if lg!=held for _,rows in [(None,data[lg])] for _,lab in rows for f,_ in lab])
        y=np.array([1.0 if ok else 0.0 for lg in SRC if lg!=held for _,lab in data[lg] for _,ok in lab])
        Vf=MLP(X.shape[1],0); Vf.fit(X,y)
        vr=[];rr=[];fnd=[]
        for name,lab in data[held]:
            F=np.array([f for f,_ in lab]); pr,_=Vf.p(F); order=list(np.argsort(-pr))
            vr.append(rtf(order,lab)); rr.append(erand(lab)); fnd.append(1.0 if any(o for _,o in lab) else 0.0)
        vrs.append(np.mean(vr)); rrs.append(np.mean(rr))
        print(f'{held:>9s}{np.mean(fnd):>13.0%}{np.mean(rr):>14.1f}{np.mean(vr):>16.1f}')
    print(f'\n{"MEAN":>9s}{"":>13s}{np.mean(rrs):>14.1f}{np.mean(vrs):>16.1f}')
    print('10 languages, one engine, one operator-edit feature space. Only the oracle differs.')
