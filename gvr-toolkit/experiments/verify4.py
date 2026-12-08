"""objdump/capstone verification harness, iteration 4."""

# Score each variant at EVERY true instruction start of code it never watched run (no cascading).
import sys, subprocess, re
from x86sem import *
def truth_of(binf,start):
    nm=subprocess.run(['objdump','--insn-width=16','-D','-b','binary','-mi386:x86-64','-M','intel',f'--start-address={start}',binf],capture_output=True,text=True).stdout
    t={}
    for ln in nm.splitlines():
        m=re.match(r'\s+([0-9a-f]+):\t((?:[0-9a-f]{2} )+)\s*\t(.*)',ln)
        if m: t[int(m.group(1),16)]=(len(m.group(2).split()),m.group(3).strip(),bytes.fromhex(m.group(2).replace(' ','')))
    return t
for v in sys.stdin.read().split():
    binf,d=v.split(':')
    probe={int(o,16):(int(L),int(y,16)) for o,L,y in (l.split() for l in open(f'{d}/probe.txt'))}
    start=min(probe); end=max(probe)
    T={a:x for a,x in truth_of(binf,start).items() if a<=end}
    watched={int(l.split()[0],16) for l in open(f'{d}/observations.txt')}
    expb=set()
    for l in open(f'{d}/experiments.txt'):
        h,L,_,_=l.split(); L=int(L)
        if L: expb.add(bytes.fromhex(h)[:L])
    import io,contextlib
    res={}
    for name,flt in [('EXAM blocks, never watched',lambda a:a not in watched and (a>>8)&1),('EXAM, bytes never run in an experiment',lambda a:a not in watched and (a>>8)&1 and T[a][2] not in expb)]:
        A=[a for a in T if flt(a)]
        lo=fo=bo=0
        for a in A:
            L,y=probe[a]; tl,tt,_=T[a]
            with contextlib.redirect_stderr(io.StringIO()): ok,_=cmp_bits(y,tt)
            lo+=L==tl; fo+=ok; bo+=(L==tl and ok)
        res[name]=(len(A),lo,fo,bo)
    print(f'{v:28s}', ' | '.join(f'{k}: n={n} len {lo/n:.1%} effects {fo/n:.1%} both {bo/n:.1%}' for k,(n,lo,fo,bo) in res.items()))
