"""Confidence calibration and self-knowledge for the self-learning net: bisection on a
confidence exponent, expected calibration error (ECE), and a 'knows vs is' check per band."""

# Does it know what it knows? Compare its calibrated confidence with actual correctness (objdump) on EXAM blocks.
import sys,subprocess,re,io,contextlib
from x86sem import sem,bits_from
binf,d=sys.argv[1:3]
probe={int(o,16):(int(L),int(y,16),int(c)/1000) for o,L,y,c in (l.split() for l in open(f'{d}/probe.txt'))}
watched={int(l.split()[0],16) for l in open(f'{d}/observations.txt')}
nm=subprocess.run(['objdump','--insn-width=16','-D','-b','binary','-mi386:x86-64','-M','intel',f'--start-address={min(probe)}',binf],capture_output=True,text=True).stdout
R=[]
for ln in nm.splitlines():
    m=re.match(r'\s+([0-9a-f]+):\t((?:[0-9a-f]{2} )+)\s*\t(.*)',ln)
    if not m: continue
    a=int(m.group(1),16)
    if a not in probe or a in watched or not (a>>8)&1: continue
    with contextlib.redirect_stderr(io.StringIO()): g,x,f,j,u=sem(m.group(3).strip())
    tb=bits_from(g,x,f,j); L,y,c=probe[a]; mask=~(1<<32) if u else ~0
    R.append((c, L==len(m.group(2).split()) and (y&mask)==(tb&mask)))
n=len(R); conf=sum(c for c,_ in R)/n; acc=sum(ok for _,ok in R)/n
print(f'{d}: exam instructions n={n}: it EXPECTED to be fully right on {conf:.1%}, ACTUALLY fully right on {acc:.1%}')
bins=[(0,.3),(.3,.5),(.5,.7),(.7,.85),(.85,.95),(.95,1.01)]; ece=0
for lo,hi in bins:
    B=[(c,ok) for c,ok in R if lo<=c<hi]
    if not B: continue
    mc=sum(c for c,_ in B)/len(B); ma=sum(ok for _,ok in B)/len(B); ece+=len(B)/n*abs(mc-ma)
    print(f'   confidence {lo:.0%}-{min(hi,1):.0%}: {len(B):4d} instr, mean confidence {mc:6.1%}, actually right {ma:6.1%}')
print(f'   expected calibration error (lower is better): {ece:.3f}')
R.sort(); k=n//5
print(f'   least-confident 20%: right {sum(ok for _,ok in R[:k])/k:.1%} | most-confident 20%: right {sum(ok for _,ok in R[-k:])/k:.1%}')
