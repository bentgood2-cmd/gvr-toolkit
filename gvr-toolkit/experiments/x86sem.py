"""x86-64 instruction-semantics reference used to validate what the self-learning net
inferred about its own instructions."""

import re,sys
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
