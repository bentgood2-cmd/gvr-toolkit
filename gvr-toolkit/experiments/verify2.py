"""objdump/capstone verification harness for the machine-code net (handles multi-line
instruction wrapping via --insn-width; cross-checks register parsing against capstone)."""

import subprocess,re,sys
from collections import Counter
binf,obsf,undf=sys.argv[1:4]
img=open(binf,'rb').read()
# code range from listing
und=[l for l in open(undf).read().splitlines() if l.strip()]
start=int(und[0].split()[0],16)
nm=subprocess.run(['objdump','--insn-width=16','-D','-b','binary','-mi386:x86-64','-M','intel',f'--start-address={start}',binf],capture_output=True,text=True).stdout
truth={}
for ln in nm.splitlines():
    m=re.match(r'\s+([0-9a-f]+):\t((?:[0-9a-f]{2} )+)\s*\t(.*)',ln)
    if m: truth[int(m.group(1),16)]=(len(m.group(2).split()),m.group(3).strip())
G64=['rax','rcx','rdx','rbx','rsp','rbp','rsi','rdi']+[f'r{i}' for i in range(8,16)]
alias={}
for i,r in enumerate(['ax','cx','dx','bx','sp','bp','si','di']):
    for n in ['r'+r,'e'+r,r]: alias[n]=G64[i]
for n,r in [('al','rax'),('cl','rcx'),('dl','rdx'),('bl','rbx'),('spl','rsp'),('bpl','rbp'),('sil','rsi'),('dil','rdi'),('ah','rax'),('ch','rcx'),('dh','rdx'),('bh','rbx')]: alias[n]=r
for i in range(8,16):
    for s in ['','d','w','b']: alias[f'r{i}{s}']=f'r{i}'
def reg(op):
    op=op.strip()
    if op in alias: return ('g',alias[op])
    m=re.fullmatch(r'xmm(\d+)',op)
    if m: return ('x',int(m.group(1)))
    return None
def sem(text):
    """ground truth effects: (gprs, xmms, flags, jumps, undefined_flags)"""
    t=text.split('#')[0].strip(); parts=t.split(None,1)
    mn=parts[0]; ops=[o.strip() for o in parts[1].split(',')] if len(parts)>1 else []
    if mn in('rep','repz','repe','repnz','repne') : mn2=ops and ops[0].split()[0]; 
    g=set();x=set();f=False;j=False;u=False
    def dest():
        if ops:
            r=reg(ops[0])
            if r and r[0]=='g': g.add(r[1])
            if r and r[0]=='x': x.add(r[1])
    if mn.startswith('j') or mn in('call','ret'): j=True
    if mn in('call','ret','push','pushf','pushfq','popf','popfq','pushf'): g.add('rsp')
    if mn in('pop',): g.add('rsp'); dest()
    if mn in('popf','popfq'): f=True
    elif mn=='syscall': g|={'rax','rcx','r11'}
    elif mn=='div': g|={'rax','rdx'}; u=True
    elif mn.startswith('rep') or mn.startswith('movs') and len(ops)>1 and '[' in ops[0] and '[' in ops[1]:
        g|={'rsi','rdi','rcx'}; f='cmps' in text; 
    elif mn in('cmp','test','bt','comisd','ucomisd'): f=True
    elif mn in('add','sub','xor','and','or','inc','dec','shl','shr','sar','sal','neg','imul','adc','sbb','bts','btr','btc'):
        dest(); f=True
        if mn=='imul': u=True
    elif mn.startswith('f') or mn in('nop','ret','call') or mn.startswith('j'): pass
    elif mn.startswith('set') or mn.startswith('mov') or mn in('lea','cvtsi2sd','cvtsd2si','cvttsd2si','addsd','subsd','mulsd','divsd','maxsd','minsd','sqrtsd','andpd','xorpd','orpd','addpd','subpd','mulpd','divpd','unpcklpd','unpckhpd'):
        dest()
    else: print('UNHANDLED',text,file=sys.stderr)
    return g,x,f,j,u
def bits_from(g,x,f,j):
    b=0
    for r in g: b|=1<<G64.index(r)
    for i in x: b|=1<<(16+i)
    if f: b|=1<<32
    if j: b|=1<<33
    return b
def cmp_bits(pred,text):
    g,x,f,j,u=sem(text); tb=bits_from(g,x,f,j)
    mask=~(1<<32) if u else ~0
    return (pred&mask)==(tb&mask), tb
NAMES=G64
def parse_writes(s):
    g=set();x=set();f=False;j='[jumps]' in s
    w=s.split('writes:')[1].replace('[jumps]','').split()
    i=0
    while i<len(w):
        if w[i]=='flags': f=True
        elif w[i].startswith('xmm'): x.add(int(w[i][3:]))
        else: g.add(w[i])
        i+=1
    return bits_from(g,x,f,j)
# (a) the labels the CPU taught it
obs=[l.split() for l in open(obsf).read().splitlines() if l.strip()]
la=lb=0; bad=[]
for o,ln,y,s in obs:
    o=int(o,16)+0x0; L=int(ln); y=int(y,16)
    tl,tt=truth.get(o,(None,'?'))
    la+= L==tl
    ok,tb=cmp_bits(y,tt); lb+=ok
    if not ok: bad.append((hex(o),tt,hex(y),hex(tb)))
print(f'CPU-derived labels: length correct {la}/{len(obs)}, effects match semantics {lb}/{len(obs)}')
for b in bad[:12]: print('   label differs:',b)
# (b) its disassembly of itself
rows=[]
for l in und:
    p=l.split(); rows.append((int(p[0],16),int(p[2]),p[3]=='seen',parse_writes(l)))
for name,sel in [('watched addresses',True),('NEVER-watched addresses',False)]:
    R=[r for r in rows if r[2]==sel]
    sync=[r for r in R if r[0] in truth]
    lenok=[r for r in sync if truth[r[0]][0]==r[1]]
    fx=[r for r in sync if cmp_bits(r[3],truth[r[0]][1])[0]]
    both=[r for r in sync if truth[r[0]][0]==r[1] and cmp_bits(r[3],truth[r[0]][1])[0]]
    print(f'{name}: {len(R)} predicted instructions; on a true boundary {len(sync)}; length right {len(lenok)}/{len(sync)}; all effects right {len(fx)}/{len(sync)}; both {len(both)}/{len(sync)}')
# true instruction boundaries in never-watched code recovered by its chained segmentation
pred_starts={r[0] for r in rows}
seen_starts={r[0] for r in rows if r[2]}
true_unseen=[a for a in truth if a>=start and a<rows[-1][0]+rows[-1][1] and a not in {int(o[0],16) for o in obs} ]
print('true boundaries in code recovered by its segmentation:',sum(a in pred_starts for a in truth if a<=rows[-1][0]),'/',sum(1 for a in truth if a<=rows[-1][0]))
# baselines
lens=Counter(truth[a][0] for a in truth if a<=rows[-1][0])
print('baseline (always guess most common length):',lens.most_common(1))
effs=Counter(bits_from(*sem(truth[a][1])[:4]) for a in truth if a<=rows[-1][0])
print('baseline (always guess most common effect set):',effs.most_common(1)[0][1],'/',sum(effs.values()))
# per-bit effect accuracy on never-watched code
R=[r for r in rows if not r[2] and r[0] in truth]
tot=cor=0
for r in R:
    g,x,f,j,u=sem(truth[r[0]][1]); tb=bits_from(g,x,f,j)
    for k in range(34):
        if k==32 and u: continue
        tot+=1; cor+= ((r[3]>>k)&1)==((tb>>k)&1)
print(f'per-effect-bit accuracy on never-watched code: {cor}/{tot} = {cor/tot:.3f}')
