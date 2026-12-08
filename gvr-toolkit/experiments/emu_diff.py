"""Differential test: run every instruction selfnet observed on the real CPU through the Unicorn
emulator (QEMU's CPU core) under the same kind of randomized state, and report disagreements.
usage: python3 emu_diff.py run_dir1 [run_dir2 ...] > emulator_report.md"""
import sys, random, collections
from unicorn import Uc, UcError, UC_ARCH_X86, UC_MODE_64, UC_PROT_ALL, UC_ERR_FETCH_UNMAPPED, UC_ERR_INSN_INVALID
from unicorn.x86_const import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

EXEC, EXPSTK = 0x31000000, 0x30000000
EXPRSP, MAGIC = EXPSTK + 0x8000, EXEC + 0x800
BASE, BASESZ = 0x400000, 0x1000000            # its image + working memory (CPU-side memory operands landed here)
GPR = [UC_X86_REG_RAX, UC_X86_REG_RCX, UC_X86_REG_RDX, UC_X86_REG_RBX, UC_X86_REG_RSP, UC_X86_REG_RBP,
       UC_X86_REG_RSI, UC_X86_REG_RDI] + [getattr(__import__('unicorn.x86_const', fromlist=['x']), f'UC_X86_REG_R{i}') for i in range(8, 16)]
XMM = [getattr(__import__('unicorn.x86_const', fromlist=['x']), f'UC_X86_REG_XMM{i}') for i in range(16)]
G64 = ['rax','rcx','rdx','rbx','rsp','rbp','rsi','rdi'] + [f'r{i}' for i in range(8, 16)]
FLAGMASK = 0x8D5
md = Cs(CS_ARCH_X86, CS_MODE_64)
PREF = {0x66,0xf2,0xf3,0x2e,0x3e,0x26,0x36,0x64,0x65,0xf0,0x67}

def signature(b):
    i = 0
    while i < len(b) and (b[i] in PREF or 0x40 <= b[i] <= 0x4f): i += 1
    if i >= len(b) - 2: return b.hex()
    if b[i] == 0x0f:
        op = b[i:i+3] if b[i+1] in (0x38, 0x3a) else b[i:i+2]
    else: op = b[i:i+1]
    m = b[i + len(op)] if i + len(op) < len(b) else 0
    return f'{op.hex()} /r{(m >> 3) & 7} {"reg" if m >> 6 == 3 else "mem"}-form'

mu = Uc(UC_ARCH_X86, UC_MODE_64)
mu.mem_map(EXEC, 0x1000, UC_PROT_ALL)
mu.mem_map(EXPSTK, 0x10000, UC_PROT_ALL)
mu.mem_map(BASE, BASESZ, UC_PROT_ALL)
rng = random.Random(1)

def run_once(win):
    mu.mem_write(EXEC, win + b'\xcc' * 16)
    mu.ctl_remove_cache(EXEC, EXEC + 0x1000)   # never execute a stale translation of earlier code
    pre_g = [rng.randrange(64) for _ in range(16)]; pre_g[4] = EXPRSP
    for r, v in zip(GPR, pre_g): mu.reg_write(r, v)
    mu.mem_write(EXPRSP, MAGIC.to_bytes(8, 'little'))
    pre_f = rng.getrandbits(64) & FLAGMASK
    mu.reg_write(UC_X86_REG_RFLAGS, pre_f | 2)
    pre_x = [rng.getrandbits(128) for _ in range(16)]
    for r, v in zip(XMM, pre_x): mu.reg_write(r, v)
    try:
        mu.emu_start(EXEC, EXEC + 0x1000, count=1)
    except UcError as e:
        if e.errno == UC_ERR_FETCH_UNMAPPED:      # control went to an unmapped target: the instruction itself completed
            pass
        elif e.errno == UC_ERR_INSN_INVALID:
            return ('error', 'invalid instruction (UC_ERR_INSN_INVALID)')
        else:                                     # memory faults, #DE, int3...: harness/mapping differences, not compared
            return ('fault', str(e))
    rip = mu.reg_read(UC_X86_REG_RIP)
    mask = 0
    for i, r in enumerate(GPR):
        if mu.reg_read(r) != pre_g[i]: mask |= 1 << i
    for i, r in enumerate(XMM):
        if mu.reg_read(r) != pre_x[i]: mask |= 1 << (16 + i)
    if (mu.reg_read(UC_X86_REG_RFLAGS) ^ pre_f) & FLAGMASK: mask |= 1 << 32
    retlen = 0
    rsp = mu.reg_read(UC_X86_REG_RSP)
    if rsp == EXPRSP - 8:
        ra = int.from_bytes(mu.mem_read(EXPRSP - 8, 8), 'little') - EXEC
        if 1 <= ra <= 15: retlen = ra
    return ('ok', rip, mask, retlen)

def emulate(win):
    """Same 4-run labeling rule selfnet's child uses on the real CPU."""
    runs = [run_once(win) for _ in range(4)]
    ok = [r for r in runs if r[0] == 'ok']
    if not ok:
        err = [r for r in runs if r[0] == 'error']
        return ('error', err[0][1]) if len(err) == 4 else ('fault', '')
    y = 0
    for _, _, m, _ in ok: y |= m
    calls = [r[3] for r in ok if r[3]]
    if calls: return ('ok', calls[0], y | 1 << 33)
    rips = {r[1] for r in ok}
    if len(rips) == 1:
        d = ok[0][1] - EXEC
        if d == 0: return ('ok', 0, y)
        if 1 <= d <= 15: return ('ok', d, y)
        return ('ok', 0, y | 1 << 33)
    inr = {r[1] - EXEC for r in ok if 1 <= r[1] - EXEC <= 15}
    return ('ok', inr.pop() if len(inr) == 1 else 0, y | 1 << 33)

bins = collections.defaultdict(lambda: {'runs': set(), 'n': 0, 'ex': None})
seen = collections.Counter()
runs = sys.argv[1:]; total = 0; errors = collections.Counter()
for r in runs:
    for line in open(f'{r}/experiments.txt'):
        h, L, y, s = line.split(); L = int(L); y = int(y, 16); b = bytes.fromhex(h)
        total += 1
        res = emulate(b)
        ins = next(md.disasm(b, 0), None); txt = f'{ins.mnemonic} {ins.op_str}' if ins else '(capstone: invalid)'
        found = []
        sig = signature(b); seen[sig] += 1
        if res[0] == 'fault': continue
        if res[0] == 'error':
            found.append(('emulator refuses an instruction the CPU runs', res[1]))
        else:
            _, eL, ey = res
            if L and eL and L != eL: found.append(('length differs', f'CPU {L} bytes, emulator {eL}'))
            cpu_only = y & ~ey & ((1 << 33) - 1); emu_only = ey & ~y & ((1 << 33) - 1)
            name = lambda m: [G64[i] for i in range(16) if m >> i & 1] + [f'xmm{i}' for i in range(16) if m >> (16 + i) & 1] + (['flags'] if m >> 32 & 1 else [])
            if cpu_only: found.append(('CPU changed something the emulator did not', ','.join(name(cpu_only))))
            if emu_only: found.append(('emulator changed something the CPU did not', ','.join(name(emu_only))))
            if (y ^ ey) >> 33 & 1: found.append(('jump behaviour differs', f'CPU jumps={y >> 33 & 1}, emulator jumps={ey >> 33 & 1}'))
        for cat, note in found:
            k = (cat, signature(b), note.split(':')[0] if cat.startswith('emulator refuses') else note)
            e = bins[k]; e['runs'].add(r); e['n'] += 1
            if e['ex'] is None: e['ex'] = (b[:L].hex() if L else b[:8].hex(), txt)

ncases = sum(v['n'] for v in bins.values())
print(f'# CPU vs Unicorn (QEMU-based) emulator report\n\nInstructions replayed: {total} (each run 4 times in the emulator with randomized registers, '
      f'flags and xmm state, exactly as selfnet ran them on the real CPU). Disagreements: {ncases} in {len(bins)} groups. '
      f'"Replicated" = seen in every independent hunt run.\n\nCaveat: a register or flag that was written but happened to keep its value '
      f'is invisible to this method on either side, so single-case differences in the effects columns can be chance; replicated groups with many cases are not.\n')
for cat in ['emulator refuses an instruction the CPU runs', 'length differs', 'jump behaviour differs',
            'CPU changed something the emulator did not', 'emulator changed something the CPU did not']:
    rows = sorted([(k, v) for k, v in bins.items() if k[0] == cat and v['n'] >= 3 and v['n'] / seen[k[1]] >= 0.5], key=lambda kv: (-len(kv[1]['runs']), -kv[1]['n']))
    if not rows: continue
    print(f'## {cat}: {len(rows)} systematic groups (disagree on at least half of the tested instructions in the group, 3+ cases)\n')
    print('| opcode group | detail | cases | of all tested in group | replicated | example bytes | capstone reads it as |\n|---|---|---|---|---|---|---|')
    for (c, sig, note), v in rows[:20]:
        print(f'| `{sig}` | {note} | {v["n"]} | {v["n"]/seen[sig]:.0%} | {"yes" if len(v["runs"]) == len(runs) else "no"} | `{v["ex"][0]}` | {v["ex"][1]} |')
    print()
