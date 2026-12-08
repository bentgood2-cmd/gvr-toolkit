"""Triage selfnet experiments: where does the real CPU disagree with the capstone disassembler?
usage: python3 anomaly_report.py run_dir1 [run_dir2 ...] > anomaly_report.md"""
import sys, collections
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone import x86 as cx
md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail = True
G64 = ['rax','rcx','rdx','rbx','rsp','rbp','rsi','rdi'] + [f'r{i}' for i in range(8, 16)]
ALIAS = {}
for i, r in enumerate(['ax','cx','dx','bx','sp','bp','si','di']):
    for n in ['r'+r, 'e'+r, r]: ALIAS[n] = G64[i]
for n, r in [('al','rax'),('cl','rcx'),('dl','rdx'),('bl','rbx'),('spl','rsp'),('bpl','rbp'),('sil','rsi'),('dil','rdi'),('ah','rax'),('ch','rcx'),('dh','rdx'),('bh','rbx')]: ALIAS[n] = r
for i in range(8, 16):
    for s in ['','d','w','b']: ALIAS[f'r{i}{s}'] = f'r{i}'
PREF = {0x66,0xf2,0xf3,0x2e,0x3e,0x26,0x36,0x64,0x65,0xf0,0x67}
UMIP = {'sldt','str','smsw','sgdt','sidt'}

def signature(b):
    i = 0
    while i < len(b) and (b[i] in PREF or 0x40 <= b[i] <= 0x4f): i += 1
    if i >= len(b) - 2: return b.hex()
    if b[i] == 0x0f:
        if b[i+1] in (0x38, 0x3a): op = b[i:i+3]; m = b[i+3] if i+3 < len(b) else 0
        else: op = b[i:i+2]; m = b[i+2]
    else: op = b[i:i+1]; m = b[i+1]
    return op.hex() + (' /r' + str((m >> 3) & 7) if True else '') + (' reg-form' if m >> 6 == 3 else ' mem-form')

def stripped_at(b):
    i = 0
    while i < len(b) and (b[i] in PREF or 0x40 <= b[i] <= 0x4f): i += 1
    return i

def stripped(b):
    i = 0
    while i < len(b) and (b[i] in PREF or 0x40 <= b[i] <= 0x4f): i += 1
    return b[i:]

def known(cat, b, ins, note=''):
    sig = signature(b); op = stripped(b)
    if 'call-length heuristic' in note: return 'artifact of my labeling heuristic'
    if cat == 'unknown to capstone' and op[:2] == b'\x0f\x0d': return 'known: prefetch / reserved-NOP space (0F 0D)'
    if cat == 'unknown to capstone' and op[:1] and 0xd8 <= op[0] <= 0xdf: return 'known: undocumented x87 alias'
    if cat == 'unknown to capstone' and op[:1] == b'\x63' and b[:1] == b'\x67': return 'capstone gap: 67-prefixed movsxd rejected'
    if cat == 'CPU wrote a register capstone does not list' and ins is not None:
        if ins.mnemonic == 'bswap' and b'\x66' in b[:stripped_at(b)]: return 'capstone gap + documented-undefined: 16-bit BSWAP (Intel: result undefined; CPU does write it)'
        if ins.mnemonic == 'cmpxchg': return 'capstone gap: implicit accumulator write of CMPXCHG missing'
        if ins.mnemonic in ('push','pop','enter','leave','pushf','popf','pushfq','popfq'): return 'capstone gap: implicit stack-pointer write missing'
    if cat == 'CPU changed flags capstone says are untouched' and ins is not None and ins.mnemonic == 'test':
        op = stripped(b)
        if op[:1] in (b'\xf6', b'\xf7') and (op[1] >> 3) & 7 == 1: return 'capstone gap: undocumented TEST alias (F6/F7 /1) decoded without effects'
        return 'capstone gap: flags effect of TEST missing'
    if cat == 'unknown to capstone' and sig[:4] in ('0f18','0f19','0f1a','0f1b','0f1c','0f1d','0f1e','0f1f'): return 'known: reserved hint-NOP space'
    if cat == 'unknown to capstone' and sig[:2] in ('d8','d9','da','db','dc','dd','de','df'): return 'known: undocumented x87 alias'
    if ins is not None and ins.mnemonic in UMIP: return 'kernel quirk: UMIP-emulated, single-step skips next instruction'
    return ''

def cs_writes(ins):
    try: _, w = ins.regs_access()
    except Exception: return None
    g, x, fl = set(), set(), False
    for r in w:
        n = ins.reg_name(r)
        if n in ALIAS: g.add(ALIAS[n])
        elif n in G64: g.add(n)
        elif n in ('rflags', 'eflags', 'flags'): fl = True
        elif n[1:3] == 'mm' and n[0] in 'xyz' and n[3:].isdigit(): x.add(int(n[3:]))
    if getattr(ins, 'eflags', 0): fl = True
    return g, x, fl

def triage(path):
    out = []
    for line in open(path):
        h, L, y, s = line.split(); L = int(L); y = int(y, 16); b = bytes.fromhex(h)
        ins = next(md.disasm(b, 0), None)
        cpu_g = {G64[i] for i in range(16) if y >> i & 1}
        cpu_x = {i for i in range(16) if y >> (16 + i) & 1}
        cpu_f = bool(y >> 32 & 1); jumped = bool(y >> 33 & 1)
        if ins is None:
            out.append(('unknown to capstone', b[:L] if L else b[:6], None, f'CPU ran it: length {L or "?"}, wrote {sorted(cpu_g) or "-"}')); continue
        branchy = ins.group(cx.X86_GRP_JUMP) or ins.group(cx.X86_GRP_CALL) or ins.group(cx.X86_GRP_RET) or ins.group(cx.X86_GRP_BRANCH_RELATIVE)
        if L and L != ins.size and not branchy:
            note = 'artifact: my call-length heuristic' if ('rsp' in cpu_g and jumped) else ''
            out.append(('length differs', b[:max(L, ins.size)], ins, f'CPU {L} bytes vs capstone {ins.size}' + (f' [{note}]' if note else '')))
            continue
        w = cs_writes(ins)
        if w is None or (L and L != ins.size): continue
        g, x, fl = w
        extra_g = cpu_g - g - ({'rsp'} if branchy else set())
        extra_x = cpu_x - x
        if extra_g or extra_x:
            out.append(('CPU wrote a register capstone does not list', b[:ins.size], ins, f'extra: {sorted(extra_g)} {["xmm%d" % i for i in sorted(extra_x)]}'))
        if cpu_f and not fl:
            out.append(('CPU changed flags capstone says are untouched', b[:ins.size], ins, ''))
    return out

runs = sys.argv[1:]
bins = collections.defaultdict(lambda: {'runs': set(), 'n': 0, 'ex': None})
total = 0
for r in runs:
    for cat, b, ins, note in triage(f'{r}/experiments.txt'):
        k = (cat, signature(b) if b else '?')
        e = bins[k]; e['runs'].add(r); e['n'] += 1; total += 1
        if e['ex'] is None: e['ex'] = (b.hex(), f'{ins.mnemonic} {ins.op_str}' if ins else '(invalid)', note, known(cat, b, ins, note))
        e.setdefault('tags', collections.Counter())[known(cat, b, ins, note) or 'UNEXPLAINED'] += 1
print(f'# CPU vs capstone anomaly report\n\nSource: {", ".join(runs)} ({sum(1 for r in runs for _ in open(f"{r}/experiments.txt"))} experiments). '
      f'{total} disagreements in {len(bins)} opcode groups. "Replicated" = found independently in every run.\n')
for cat in ['unknown to capstone', 'length differs', 'CPU wrote a register capstone does not list', 'CPU changed flags capstone says are untouched']:
    rows = sorted([(k, v) for k, v in bins.items() if k[0] == cat], key=lambda kv: (-len(kv[1]['runs']), -kv[1]['n']))
    if not rows: continue
    print(f'## {cat} ({sum(v["n"] for _, v in rows)} cases, {len(rows)} groups)\n')
    print('| opcode group | cases | replicated | example bytes | capstone says | CPU observed | tag |\n|---|---|---|---|---|---|---|')
    for (c, sig), v in rows[:15]:
        hx, cs_txt, note, tag = v['ex']
        print(f'| `{sig}` | {v["n"]} | {"yes" if len(v["runs"]) == len(runs) else "no"} | `{hx}` | {cs_txt} | {note} | {tag or "UNEXPLAINED"} |')
    print()

tags = collections.Counter()
for k, v in bins.items(): tags.update(v.get('tags', {}))
print('## Summary by explanation\n')
for t, n in tags.most_common(): print(f'- {t}: {n}')
unexp = sorted([(k, v) for k, v in bins.items() if v.get('tags', {}).get('UNEXPLAINED')], key=lambda kv: (-len(kv[1]['runs']), -kv[1]['tags']['UNEXPLAINED']))
print('\n## Still unexplained (replicated first)\n')
print('| category | opcode group | cases | replicated | example | capstone says | CPU observed |\n|---|---|---|---|---|---|---|')
for (c, sig), v in unexp[:20]:
    hx, cs_txt, note, _ = v['ex']
    print(f'| {c} | `{sig}` | {v["tags"]["UNEXPLAINED"]} | {"yes" if len(v["runs"]) == len(runs) else "no"} | `{hx}` | {cs_txt} | {note} |')
