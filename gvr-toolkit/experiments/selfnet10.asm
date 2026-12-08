; selfnet10: calibration also uses held-out SELF-STUDY observations that fall on instruction
; starts found by its own segmentation -- code it never watched run -- so its confidence about
; unfamiliar code is fitted on unfamiliar code.
;
; selfnet9: SELF-KNOWLEDGE. For every prediction about its own code it computes a confidence
; (probability its length AND all effects are right), calibrates it on its own held-out
; instructions, and writes selfknowledge.txt: how much of itself it believes it understands,
; its least-confident instructions, and what it was never allowed to test.
; Anomaly-hunting build: -DFIT=0 -DNGENV=100 -DEPOCHSV=5 (surprise-driven exploration).
;
; selfnet8: OPT=1 (default): the final training phase uses minibatches of 32 and the Adam
; optimizer (lr 0.002, 40 epochs) instead of one-sample SGD (OPT=0: selfnet7 behaviour).
;
; selfnet7: STUDY=1 (default): before evolving, it SELF-STUDIES -- it runs the instruction
; starting at every byte offset of the EVEN 256-byte blocks of its own code in the sandbox
; (no disassembler needed: every offset is a valid experiment). The ODD blocks are never read
; for experiments; they are the exam for checking generalization.
;
; selfnet6: AUG=1 (default): every time it trains on an instruction whose length the CPU
; told it, the bytes AFTER that instruction are replaced with random bits -- so it learns that
; what follows an instruction is irrelevant. VALLEAK: experiments are rejected when they equal a test
; or validation instruction (VALLEAK=1, default; VALLEAK=0 tested: no gain).
;
; selfnet5: FIT=1 (default) scores each experiment by how much learning from it would improve
; predictions on a held-out VALIDATION slice of its own code (gradient alignment g_x . g_val,
; all weights). FIT=0 scores by surprise (selfnet4). Validation = 1/4 of watched training
; instructions; withheld during evolution, merged back for final training. Test untouched.
;
; selfnet4 (EVOLVE=2, default): FRACTAL evolution. Each genome is 24 bytes: 16 instruction
; bytes + 8 operator bytes. ONE operator, decoded from the operator bytes, mutates and
; crosses the WHOLE genome -- including the operator bytes themselves. The rule that evolves
; the experiments is the same rule that evolves itself; no separate meta-level.
;   operator bytes: g0 flips=1+(g0&3)  g1 reach=1+(g1%24)  g2 crossover=g2/256
;                   g4 immigration=g4/1024  g5 byte-replace(vs bit-flip)=g5/256  g3,g6,g7 free
; EVOLVE=1: two-level self-adaptation (selfnet3).  EVOLVE=0: random control.
;
; selfnet3: a neural network in raw x86-64 machine code that learns what its own
; instructions do -- first by WATCHING itself run (CPU single-step trap), then by
; EXPERIMENTING: it evolves variants of its own instructions and runs each one inside a
; sandboxed child process, observing the true effect on the CPU.
;
;   Evolution to learn : a population of experiments; fitness = how much the outcome
;                        SURPRISES the network (curiosity). It breeds what it doesn't know.
;   Evolving the evolver: every individual carries its own mutation operator genes
;                        (bit flips, reach into the instruction, crossover rate). Those genes
;                        mutate and are selected along with the experiments (self-adaptation).
;   Build with -DEVOLVE=0 for the control: same budget, purely random mutation.
;
; No libc, no linker, no compiler. nasm -f bin selfnet3.asm -o selfnet3

BITS 64
BASE    equ 0x400000
org BASE

%ifndef EVOLVE
%define EVOLVE 1
%endif
%ifndef OPT
%define OPT 1
%endif
%ifndef STUDY
%define STUDY 1
%endif
%ifndef AUG
%define AUG 1
%endif
%ifndef VALLEAK
%define VALLEAK 1
%endif
%ifndef FIT
%define FIT 1
%endif
%ifndef SEEDV
%define SEEDV 0x9E3779B97F4A7C15
%endif

NI      equ 128
%ifndef HIDDEN
%define HIDDEN 256
%endif
%ifndef OWNREP
%define OWNREP 10
%endif
NH      equ HIDDEN
NO      equ 50
NB      equ 34
MAXOFF  equ 16384
%ifndef MAXSV
%define MAXSV 70000
%endif
MAXS    equ MAXSV
BUDGET  equ 3000000
GEN     equ 1000            ; experiments per generation
%ifndef NGENV
%define NGENV 40
%endif
NGEN    equ NGENV               ; generations x 1000 experiments
%ifndef EPOCHSV
%define EPOCHSV 40
%endif
%if OPT
EPOCHS  equ EPOCHSV
REPORT  equ 10
%else
EPOCHS  equ 15
REPORT  equ 5
%endif
BATCH   equ 32
NPAR    equ NI*NH + NH + NH*NO + NO
HTBITS  equ 17
HTMASK  equ (1 << HTBITS) - 1

; sandbox memory
SHM     equ 0x7d0000000000  ; shared with the child: harness state + results
SHMSIZE equ 0x30000
EXEC    equ 0x31000000      ; page where one experimental instruction runs
EXPSTK  equ 0x30000000      ; scratch stack for experiments
EXPRSP  equ EXPSTK + 0x8000
MAGIC   equ EXEC + 0x800    ; planted return address
; SHM layout
S_PHASE   equ 0
S_SIGNO   equ 4
S_NCAND   equ 8
S_RNG     equ 32
S_POSTRIP equ 40
S_POSTF   equ 48
S_PREF    equ 56
S_PREG    equ 64
S_POSTG   equ 192
S_SAVEDG  equ 320
S_SAVEDFX equ 512
S_PREX    equ 1024
S_POSTX   equ 1280
S_VAR     equ 1536
S_RUNRIP  equ 1552
S_RUNMASK equ 1584
S_RUNOK   equ 1616
S_RUNRET  equ 1624
S_SA      equ 1664
S_ALTT    equ 1704
S_CAND    equ 4096          ; GEN x 16 bytes
S_ALTSTK  equ 40960         ; 64 KB signal stack
S_RES     equ 131072        ; GEN x 32-byte records

%macro STR 2+
%1: db %2
%{1}_len equ $ - %1
%endmacro
%macro PRINT 1
    mov esi, %1
    mov edx, %{1}_len
    call puts
%endmacro

ehdr:
    db 0x7F, "ELF", 2, 1, 1, 0
    times 8 db 0
    dw 2, 0x3E
    dd 1
    dq _start
    dq phdr - ehdr
    dq 0
    dd 0
    dw ehdrsize, phdrsize, 1, 0, 0, 0
ehdrsize equ $ - ehdr
phdr:
    dd 1, 7
    dq 0, BASE, BASE, FILESZ, MEMSZ, 0x1000
phdrsize equ $ - phdr

CODE_OFF     equ _start - BASE
CODE_END_OFF equ code_end - BASE

; ================= main =================
_start:
    mov dword [OUTFD], 1
    mov rax, [SEED0]
    mov [SEED], rax
    mov eax, 13
    mov edi, 5
    mov esi, SIGACT
    xor edx, edx
    mov r10d, 8
    syscall

    pushfq                          ; ---- trap flag ON ----
    or qword [rsp], 0x100
    popfq
    PRINT s_banner
    mov eax, CODE_END_OFF - CODE_OFF
    call putu
    PRINT s_banner2
    mov edi, W1
    mov ecx, 64
    movsd xmm8, [S1]
    call fill_rand
    movdqu xmm0, [_start]
    movdqu [S_BYTES], xmm0
    mov byte [S_LEN], 3
    mov rax, 0x2AAAAAAAA
    mov [S_Y], rax
    xor ebx, ebx
    call train_one
    call train_one
    call predict
    pushfq                          ; ---- trap flag OFF ----
    and qword [rsp], ~0x100
    popfq

    PRINT s_watched
    mov rax, [TRAPS]
    call putu
    PRINT s_watched2
    mov eax, [NDIST]
    call putu
    PRINT s_watched3

    call build_dataset
    call init_weights
    call setup_sandbox
    test eax, eax
    jz .sb
    PRINT s_nosb
    jmp .post
.sb:
%if STUDY
    call self_study
%endif
    call evolve
.post:
    call merge_val
    call compute_novel
    call evaluate
    PRINT s_ds1
    mov eax, [CNT + 8]
    call putu
    PRINT s_ds2
    mov eax, [NEXP]
    call putu
    PRINT s_ds3
    mov eax, [CNT + 24]
    call putu
    PRINT s_ds4
    mov eax, [CNT + 40]
    call putu
    PRINT s_ds5
    mov eax, [CNT + 72]
    call putu
    PRINT s_ds6
    call dump_observations
    call dump_experiments
    mov r12d, OWNREP - 1
.rep:
    test r12d, r12d
    jz .repd
    xor ebx, ebx
.ro:
    cmp ebx, [NOWN]
    jae .rn
    cmp byte [S_SET + rbx], 0
    jne .rs
    mov eax, [NTRAIN]
    mov [PERM + rax*4], ebx
    inc dword [NTRAIN]
.rs:
    inc ebx
    jmp .ro
.rn:
    dec r12d
    jmp .rep
.repd:

%if OPT
    mov rax, [ONE]
    mov [B1T], rax
    mov [B2T], rax
%endif
    xor r12d, r12d
.ep:
    inc r12d
    call shuffle
    xor r13d, r13d
.k:
    cmp r13d, [NTRAIN]
    jae .ke
    mov ebx, [PERM + r13*4]
%if OPT
    call train_acc
    inc r13d
    test r13d, BATCH - 1
    jnz .k
    call adam_step
    jmp .k
%else
    call train_one
    inc r13d
    jmp .k
%endif
.ke:
%if OPT
    test r13d, BATCH - 1
    jz .kd
    call adam_step
.kd:
%endif
    mov eax, r12d
    xor edx, edx
    mov ecx, REPORT
    div ecx
    test edx, edx
    jnz .nr
    call evaluate
    call report
.nr:
    cmp r12d, EPOCHS
    jb .ep

    call calibrate
    call listing
    call probe
    call write_selfknowledge
    mov eax, 60
    xor edi, edi
    syscall

; ================= dataset from watching itself =================
build_dataset:
    mov dword [NS], 0
    mov dword [NTRAIN], 0
    mov r14d, -1
    mov ebx, CODE_OFF
.l:
    cmp ebx, CODE_END_OFF
    jae .d
    cmp byte [SEEN + rbx], 0
    je .n
    test r14d, r14d
    js .set
    mov eax, ebx
    sub eax, r14d
    cmp eax, 15
    ja .set
    mov ecx, [NS]
    mov [S_OFF + rcx*4], r14d
    mov [S_LEN + rcx], al
    mov rdi, rcx
    shl rdi, 4
    movdqu xmm0, [r14 + BASE]
    movdqu [S_BYTES + rdi], xmm0
    mov rdx, [WMASK + r14*8]
    mov r8d, [SUCC2 + r14*4]
    test r8d, r8d
    jnz .br
    mov r8d, [SUCC1 + r14*4]
    test r8d, r8d
    jz .nb
    dec r8d
    lea r9d, [r14 + rax]
    cmp r8d, r9d
    je .nb
.br:
    bts rdx, 33
.nb:
    mov [S_Y + rcx*8], rdx
    mov r8d, ecx
    and r8d, 3
    cmp r8d, 3
    sete r8b
    mov [S_SET + rcx], r8b
    test r8b, r8b
    jnz .t
    mov r9d, [NOWNTR]
    inc dword [NOWNTR]
    and r9d, 3
    cmp r9d, 1
    jne .tr0
    mov byte [S_SET + rcx], 5       ; validation
    jmp .t
.tr0:
    mov r9d, [NTRAIN]
    mov [PERM + r9*4], ecx
    inc dword [NTRAIN]
.t:
    inc dword [NS]
.set:
    mov r14d, ebx
.n:
    inc ebx
    jmp .l
.d:
    mov eax, [NS]
    mov [NOWN], eax
    xor ebx, ebx
.h:
    cmp ebx, [NOWN]
    jae .hd
    mov rsi, rbx
    shl rsi, 4
    add rsi, S_BYTES
    call ht_insert
    inc ebx
    jmp .h
.hd:
    ret

; held-out own instruction is "novel" if no training sample (watched or experimental)
; has the same instruction bytes
compute_novel:
    xor ebx, ebx
.i:
    cmp ebx, [NOWN]
    jae .d
    mov byte [S_NOVEL + rbx], 0
    cmp byte [S_SET + rbx], 1
    jne .ni
    mov byte [S_NOVEL + rbx], 1
    xor r14d, r14d
.j:
    cmp r14d, [NS]
    jae .ni
    movzx eax, byte [S_SET + r14]
    cmp eax, 0
    je .cmp
    cmp eax, 3
    jne .nj
.cmp:
    movzx ecx, byte [S_LEN + rbx]
    mov rsi, rbx
    shl rsi, 4
    add rsi, S_BYTES
    mov rdi, r14
    shl rdi, 4
    add rdi, S_BYTES
    repe cmpsb
    jne .nj
    mov byte [S_NOVEL + rbx], 0
    jmp .ni
.nj:
    inc r14d
    jmp .j
.ni:
    inc ebx
    jmp .i
.d:
    ret

; ================= hash set of instruction windows =================
hash16:                             ; rsi -> 16 bytes; rax = nonzero hash
    mov rdx, 0x9E3779B97F4A7C15
    mov rax, [rsi]
    imul rax, rdx
    xor rax, [rsi + 8]
    imul rax, rdx
    mov rcx, rax
    shr rcx, 29
    xor rax, rcx
    imul rax, rdx
    or rax, 1
    ret

ht_insert:                          ; eax = 1 if already present, else inserts, eax = 0
    call hash16
    mov rcx, rax
    shr rcx, 64 - HTBITS
.p:
    mov rdx, [HT + rcx*8]
    test rdx, rdx
    jz .ins
    cmp rdx, rax
    je .found
    inc ecx
    and ecx, HTMASK
    jmp .p
.ins:
    mov [HT + rcx*8], rax
    xor eax, eax
    ret
.found:
    mov eax, 1
    ret

; ================= sandbox =================
setup_sandbox:
    mov eax, 9
    mov rdi, SHM
    mov esi, SHMSIZE
    mov edx, 3
    mov r10d, 0x100021              ; MAP_SHARED|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE
    mov r8, -1
    xor r9d, r9d
    syscall
    mov rdx, SHM
    cmp rax, rdx
    jne .fail
    mov eax, 9
    mov edi, EXEC
    mov esi, 4096
    mov edx, 7
    mov r10d, 0x100022
    mov r8, -1
    xor r9d, r9d
    syscall
    cmp rax, EXEC
    jne .fail
    mov eax, 9
    mov edi, EXPSTK
    mov esi, 0x10000
    mov edx, 3
    mov r10d, 0x100022
    mov r8, -1
    xor r9d, r9d
    syscall
    cmp rax, EXPSTK
    jne .fail
    xor eax, eax
    ret
.fail:
    mov eax, 1
    ret

; parent: run the GEN candidates in SHM inside a fresh child process
run_child:
    mov r15, SHM
    mov dword [r15 + S_PHASE], 0
    call rand_u64
    mov [r15 + S_RNG], rax
    mov eax, 57                     ; fork
    syscall
    test eax, eax
    jz child_main
    js .f
    mov edi, eax
    mov eax, 61                     ; wait4(pid, 0, 0, 0)
    xor esi, esi
    xor edx, edx
    xor r10d, r10d
    syscall
.f:
    ret

; ---------- everything below until child_end runs only in the child ----------
child_main:
    mov r15, SHM
    lea rax, [r15 + S_ALTSTK]
    mov [r15 + S_ALTT], rax
    mov qword [r15 + S_ALTT + 8], 0
    mov qword [r15 + S_ALTT + 16], 65536
    mov eax, 131                    ; sigaltstack
    lea rdi, [r15 + S_ALTT]
    xor esi, esi
    syscall
    mov qword [r15 + S_SA], exp_handler
    mov qword [r15 + S_SA + 8], 0x0C000004  ; SA_SIGINFO|SA_RESTORER|SA_ONSTACK
    mov qword [r15 + S_SA + 16], restorer
    mov qword [r15 + S_SA + 24], 0
    xor ebx, ebx
.sig:
    movzx edi, byte [SIGLIST + rbx]
    mov eax, 13
    lea rsi, [r15 + S_SA]
    xor edx, edx
    mov r10d, 8
    syscall
    inc ebx
    cmp ebx, 5
    jb .sig
    mov eax, 10                     ; mprotect own code read+exec only
    mov edi, BASE
    mov esi, FILESZ + 4095
    and esi, ~4095
    mov edx, 5
    syscall
    mov eax, 37                     ; alarm(60): hard stop
    mov edi, 60
    syscall
    mov edi, EXEC
    mov al, 0xCC
    mov ecx, 4096
    rep stosb
    xor r14d, r14d
.c:
    cmp r14d, [r15 + S_NCAND]
    jae .exit
    mov rax, r14
    shl rax, 4
    movdqu xmm0, [r15 + S_CAND + rax]
    movdqu [r15 + S_VAR], xmm0
    mov r13, r14
    shl r13, 5
    lea r13, [r15 + r13 + S_RES]
    movdqu [r13], xmm0
    mov byte [r13 + 16], 0
    mov byte [r13 + 17], 0
    mov qword [r13 + 24], 0
    call forbidden
    test eax, eax
    jnz .nx
    xor r12d, r12d
.run:
    movdqu xmm0, [r15 + S_VAR]
    mov edi, EXEC
    movdqu [rdi], xmm0
    xor ebx, ebx
.pg:
    call crand
    and eax, 63
    mov [r15 + S_PREG + rbx*8], rax
    inc ebx
    cmp ebx, 16
    jb .pg
    mov qword [r15 + S_PREG + 32], EXPRSP
    mov qword [EXPRSP], MAGIC
    call crand
    and eax, 0x8D5
    mov [r15 + S_PREF], rax
    xor ebx, ebx
.px:
    call crand
    mov [r15 + S_PREX + rbx*8], rax
    inc ebx
    cmp ebx, 32
    jb .px
    int3                            ; handler swaps in the experiment, runs ONE instruction
    cmp dword [r15 + S_SIGNO], 5
    je .ok
    mov byte [r15 + S_RUNOK + r12], 0
    jmp .rn
.ok:
    mov byte [r15 + S_RUNOK + r12], 1
    mov rax, [r15 + S_POSTRIP]
    mov [r15 + S_RUNRIP + r12*8], rax
    xor r9d, r9d
    xor ecx, ecx
.mg:
    mov rax, [r15 + S_POSTG + rcx*8]
    cmp rax, [r15 + S_PREG + rcx*8]
    je .mg2
    bts r9, rcx
.mg2:
    inc ecx
    cmp ecx, 16
    jb .mg
    xor ecx, ecx
.mx:
    mov rax, [r15 + S_POSTX + rcx*8]
    cmp rax, [r15 + S_PREX + rcx*8]
    je .mx2
    mov edx, ecx
    shr edx, 1
    add edx, 16
    bts r9, rdx
.mx2:
    inc ecx
    cmp ecx, 32
    jb .mx
    mov rax, [r15 + S_POSTF]
    xor rax, [r15 + S_PREF]
    test eax, 0x8D5
    jz .mf
    bts r9, 32
.mf:
    mov [r15 + S_RUNMASK + r12*8], r9
    mov qword [r15 + S_RUNRET + r12*8], 0
    cmp qword [r15 + S_POSTG + 32], EXPRSP - 8
    jne .rn
    mov rax, [EXPRSP - 8]           ; a call pushed its return address = EXEC + length
    sub rax, EXEC
    lea rdx, [rax - 1]
    cmp rdx, 15
    jae .rn
    mov [r15 + S_RUNRET + r12*8], rax
.rn:
    inc r12d
    cmp r12d, 4
    jb .run
    call derive
.nx:
    inc r14d
    jmp .c
.exit:
    mov eax, 60
    xor edi, edi
    syscall

crand:
    mov rax, [r15 + S_RNG]
    mov rdx, rax
    shl rdx, 13
    xor rax, rdx
    mov rdx, rax
    shr rdx, 7
    xor rax, rdx
    mov rdx, rax
    shl rdx, 17
    xor rax, rdx
    mov [r15 + S_RNG], rax
    ret

; refuse anything that could reach the kernel or change protection/CPU state:
; syscall, sysenter, sysret, sysexit, int n, and the 0F 01 / 0F AE groups
forbidden:
    xor ecx, ecx
.l:
    movzx eax, byte [r15 + S_VAR + rcx]
    cmp al, 0xCD
    je .bad
    cmp al, 0x0F
    jne .n
    movzx edx, byte [r15 + S_VAR + rcx + 1]
    cmp dl, 0x05
    je .bad
    cmp dl, 0x34
    je .bad
    cmp dl, 0x35
    je .bad
    cmp dl, 0x07
    je .bad
    cmp dl, 0x01
    je .bad
    cmp dl, 0xAE
    je .bad
.n:
    inc ecx
    cmp ecx, 15
    jb .l
    cmp byte [r15 + S_VAR + 15], 0xCD
    je .bad
    xor eax, eax
    ret
.bad:
    mov eax, 1
    ret

; combine the 4 runs into one observation: length, effects, jumps
derive:
    xor r9d, r9d
    xor r10d, r10d
    xor r11d, r11d
    xor ecx, ecx
.a:
    cmp byte [r15 + S_RUNOK + rcx], 0
    je .an
    inc r10d
    or r9, [r15 + S_RUNMASK + rcx*8]
    mov rax, [r15 + S_RUNRET + rcx*8]
    test rax, rax
    jz .an
    mov r11, rax
.an:
    inc ecx
    cmp ecx, 4
    jb .a
    test r10d, r10d
    jnz .some
    mov byte [r13 + 17], 1          ; every run crashed
    ret
.some:
    mov byte [r13 + 17], 2
    xor edx, edx
    test r11, r11
    jz .nc
    mov rdx, r11                    ; call: length from pushed return address
    bts r9, 33
    jmp .st
.nc:
    xor ecx, ecx
.f:
    cmp byte [r15 + S_RUNOK + rcx], 0
    jne .ff
    inc ecx
    jmp .f
.ff:
    mov rax, [r15 + S_RUNRIP + rcx*8]
    mov r8d, 1
    xor ecx, ecx
.g:
    cmp byte [r15 + S_RUNOK + rcx], 0
    je .gn
    cmp rax, [r15 + S_RUNRIP + rcx*8]
    je .gn
    xor r8d, r8d
.gn:
    inc ecx
    cmp ecx, 4
    jb .g
    test r8d, r8d
    jz .diff
    sub rax, EXEC
    jz .st                          ; still at the same instruction (rep): length unknown
    lea rcx, [rax - 1]
    cmp rcx, 15
    jae .far
    mov rdx, rax                    ; fell through: length = distance moved
    jmp .st
.far:
    bts r9, 33                      ; went far away: a jump
    jmp .st
.diff:
    bts r9, 33                      ; outcome depended on state: conditional jump
    xor r8, r8
    xor ecx, ecx
.h:
    cmp byte [r15 + S_RUNOK + rcx], 0
    je .hn
    mov rax, [r15 + S_RUNRIP + rcx*8]
    sub rax, EXEC
    lea r10, [rax - 1]
    cmp r10, 15
    jae .hn
    test r8, r8
    jnz .hc
    mov r8, rax
    jmp .hn
.hc:
    cmp r8, rax
    je .hn
    mov r8, -1
.hn:
    inc ecx
    cmp ecx, 4
    jb .h
    cmp r8, -1
    je .st
    mov rdx, r8
.st:
    mov [r13 + 16], dl
    mov [r13 + 24], r9
    ret

; SIGTRAP/SEGV/ILL/FPE/BUS in the child. Phase 0 (from int3): save the harness context and
; replace it with the experiment's CPU state + trap flag. Phase 1 (after the one
; instruction, or its fault): record the result and put the harness context back.
exp_handler:
    mov r15, SHM
    mov r8, rdx
    mov r11, [r8 + 224]
    cmp dword [r15 + S_PHASE], 0
    jne .post
    xor ecx, ecx
.s:
    mov rax, [r8 + 40 + rcx*8]
    mov [r15 + S_SAVEDG + rcx*8], rax
    inc ecx
    cmp ecx, 19
    jb .s
    xor ecx, ecx
.sf:
    movdqu xmm0, [r11 + rcx]
    movdqu [r15 + S_SAVEDFX + rcx], xmm0
    add ecx, 16
    cmp ecx, 512
    jb .sf
    xor ecx, ecx
.lg:
    movzx edx, byte [GMAP + rcx]
    mov rax, [r15 + S_PREG + rcx*8]
    mov [r8 + 40 + rdx*8], rax
    inc ecx
    cmp ecx, 16
    jb .lg
    mov qword [r8 + 168], EXEC
    mov rax, [r15 + S_PREF]
    or rax, 0x102
    mov [r8 + 176], rax
    xor ecx, ecx
.lx:
    movdqu xmm0, [r15 + S_PREX + rcx]
    movdqu [r11 + 160 + rcx], xmm0
    add ecx, 16
    cmp ecx, 256
    jb .lx
    call .xbv
    mov dword [r15 + S_PHASE], 1
    ret
.post:
    mov [r15 + S_SIGNO], edi
    xor ecx, ecx
.pg:
    movzx edx, byte [GMAP + rcx]
    mov rax, [r8 + 40 + rdx*8]
    mov [r15 + S_POSTG + rcx*8], rax
    inc ecx
    cmp ecx, 16
    jb .pg
    mov rax, [r8 + 168]
    mov [r15 + S_POSTRIP], rax
    mov rax, [r8 + 176]
    mov [r15 + S_POSTF], rax
    xor ecx, ecx
.px:
    movdqu xmm0, [r11 + 160 + rcx]
    movdqu [r15 + S_POSTX + rcx], xmm0
    add ecx, 16
    cmp ecx, 256
    jb .px
    xor ecx, ecx
.rg:
    mov rax, [r15 + S_SAVEDG + rcx*8]
    mov [r8 + 40 + rcx*8], rax
    inc ecx
    cmp ecx, 19
    jb .rg
    xor ecx, ecx
.rf:
    movdqu xmm0, [r15 + S_SAVEDFX + rcx]
    movdqu [r11 + rcx], xmm0
    add ecx, 16
    cmp ecx, 512
    jb .rf
    call .xbv
    mov dword [r15 + S_PHASE], 0
    ret
.xbv:                               ; mark x87+SSE state present so the kernel restores it
    cmp dword [r11 + 464], 0x46505853
    jne .xr
    or qword [r11 + 512], 3
.xr:
    ret
child_end:

; ================= evolution =================
; population genome: 16-byte instruction window + operator genes
;   M = bit flips per offspring (1..4)   R = reach: flips land in bytes [0,R)   C = crossover rate /256
evolve:
    mov eax, [NTRAIN]
    mov [NSEEDS], eax
    xor ecx, ecx
.cs:
    cmp ecx, eax
    jae .cd
    mov edx, [PERM + rcx*4]
    mov [SEEDS + rcx*4], edx
    inc ecx
    jmp .cs
.cd:
    PRINT s_evo_head
    xor r12d, r12d
.g:
    call make_offspring
    mov r15, SHM
    mov dword [r15 + S_NCAND], GEN
    xor ecx, ecx
.cp:
    mov rax, rcx
    shl rax, 4
    movdqu xmm0, [NEWW + rax]
    movdqu [r15 + S_CAND + rax], xmm0
    inc ecx
    cmp ecx, GEN
    jb .cp
    call run_child
    call collect
    call train_new
    inc r12d
    mov eax, r12d
    xor edx, edx
    mov ecx, 5
    div ecx
    test edx, edx
    jnz .nr
    call gen_report
.nr:
    cmp r12d, NGEN
    jb .g
    ret

rand_below:                         ; ecx = n -> eax = uniform in [0,n)  (clobbers rdx)
    push rcx
    call rand_u64
    pop rcx
    xor edx, edx
    div rcx
    mov eax, edx
    ret

random_seed_into:                   ; rdi -> 16-byte destination; eax = seed's length
    push rdi
    mov ecx, [NSEEDS]
    call rand_below
    mov eax, [SEEDS + rax*4]
    mov rsi, rax
    shl rsi, 4
    movdqu xmm0, [S_BYTES + rsi]
    pop rdi
    movdqu [rdi], xmm0
    movzx eax, byte [S_LEN + rax]
    ret

tournament:                         ; eax = index of fittest of 3 random members of POP
    mov ecx, GEN
    call rand_below
    mov r8d, eax
    mov r9d, 2
.t:
    mov ecx, GEN
    call rand_below
    movsd xmm0, [POPF + rax*8]
    comisd xmm0, [POPF + r8*8]
    jbe .n
    mov r8d, eax
.n:
    dec r9d
    jnz .t
    mov eax, r8d
    ret

make_offspring:
    xor ebx, ebx
.i:
    mov rdi, rbx
    shl rdi, 4
    add rdi, NEWW
    mov rbp, rdi                    ; rbp -> child's window
%if EVOLVE == 2
    lea r13, [NEWG + rbx*8]         ; r13 -> child's operator bytes
    test r12d, r12d
    jnz .f_breed
    mov rdi, rbp
    call random_seed_into
    call rand_u64
    mov [r13], rax                  ; random operator to start
    jmp .f_ops
.f_breed:
    call tournament
    mov rsi, rax
    shl rsi, 4
    movdqu xmm0, [POPW + rsi]
    movdqu [rbp], xmm0
    mov rdx, [POPG + rax*8]
    mov [r13], rdx
    mov ecx, 1024                   ; immigration, at the rate the genome itself encodes
    call rand_below
    movzx edx, byte [r13 + 4]
    cmp eax, edx
    jae .f_cx
    mov rdi, rbp
    call random_seed_into
.f_cx:
    mov ecx, 256                    ; crossover across all 24 bytes (operator included)
    call rand_below
    movzx edx, byte [r13 + 2]
    cmp eax, edx
    jae .f_ops
    call tournament
    mov r10d, eax
    mov ecx, 23
    call rand_below
    inc eax
.f_cxl:
    cmp eax, 16
    jae .f_cg
    mov rsi, r10
    shl rsi, 4
    mov dl, [POPW + rsi + rax]
    mov [rbp + rax], dl
    jmp .f_cn
.f_cg:
    mov dl, [POPG + r10*8 + rax - 16]
    mov [r13 + rax - 16], dl
.f_cn:
    inc eax
    cmp eax, 24
    jb .f_cxl
.f_ops:                             ; decode this genome's operator...
    movzx eax, byte [r13]
    and eax, 3
    inc eax
    mov [NEWM + rbx], al
    mov r10d, eax
    movzx eax, byte [r13 + 1]
    xor edx, edx
    mov ecx, 24
    div ecx
    inc edx
    mov [NEWR + rbx], dl
    mov al, [r13 + 2]
    mov [NEWC + rbx], al
    mov al, [r13 + 4]
    mov [NEWIM + rbx], al
    mov al, [r13 + 5]
    mov [NEWRP + rbx], al
.f_fl:                              ; ...and apply it to the whole genome, itself included
    movzx ecx, byte [NEWR + rbx]
    call rand_below
    mov r11d, eax
    lea rdi, [rbp + r11]
    cmp r11d, 16
    jb .f_tg
    lea rdi, [r13 + r11 - 16]
.f_tg:
    push rdi
    mov ecx, 256
    call rand_below
    pop rdi
    cmp al, [NEWRP + rbx]
    jb .f_rep
    push rdi
    mov ecx, 8
    call rand_below
    pop rdi
    mov ecx, eax
    mov al, 1
    shl al, cl
    xor [rdi], al
    jmp .f_nx
.f_rep:
    push rdi
    call rand_u64
    pop rdi
    mov [rdi], al
.f_nx:
    dec r10d
    jnz .f_fl
    jmp .nexti
%elif EVOLVE == 1
    test r12d, r12d
    jz .fresh
    mov ecx, 10
    call rand_below
    test eax, eax
    jnz .breed
    ; immigrant: fresh window from own code, operator genes from a fit parent
    mov rdi, rbp
    call random_seed_into
    call tournament
    jmp .genes
.breed:
    call tournament
    mov r10d, eax
    mov rsi, rax
    shl rsi, 4
    movdqu xmm0, [POPW + rsi]
    movdqu [rbp], xmm0
    mov eax, r10d
.genes:
    mov r10d, eax                   ; inherit and meta-mutate operator genes
    movzx eax, byte [POPM + r10]
    mov [NEWM + rbx], al
    movzx eax, byte [POPR + r10]
    mov [NEWR + rbx], al
    movzx eax, byte [POPC + r10]
    mov [NEWC + rbx], al
    call meta_mutate
    ; crossover with a second parent
    mov ecx, 256
    call rand_below
    cmp al, [NEWC + rbx]
    jae .flip
    call tournament
    mov rsi, rax
    shl rsi, 4
    add rsi, POPW
    mov ecx, 15
    call rand_below
    inc eax                         ; cut point 1..15
.cx:
    mov dl, [rsi + rax]
    mov [rbp + rax], dl
    inc eax
    cmp eax, 16
    jb .cx
    jmp .flip
.fresh:
    mov rdi, rbp
    call random_seed_into
    mov ecx, 2
    call rand_below
    inc eax
    mov [NEWM + rbx], al
    mov ecx, 16
    call rand_below
    inc eax
    mov [NEWR + rbx], al
    mov ecx, 256
    call rand_below
    mov [NEWC + rbx], al
%else
    mov rdi, rbp                    ; control: random own instruction, 1-2 flips inside it
    call random_seed_into
    mov [NEWR + rbx], al
    mov ecx, 2
    call rand_below
    inc eax
    mov [NEWM + rbx], al
    mov byte [NEWC + rbx], 0
%endif
.flip:
    movzx r10d, byte [NEWM + rbx]
.fl:
    movzx ecx, byte [NEWR + rbx]
    call rand_below
    mov r11d, eax
    mov ecx, 8
    call rand_below
    mov ecx, eax
    mov al, 1
    shl al, cl
    xor [rbp + r11], al
    dec r10d
    jnz .fl
.nexti:
    inc ebx
    cmp ebx, GEN
    jb .i
    ret

meta_mutate:                        ; each gene of offspring rbx changes with p = 1/4
    mov ecx, 4
    call rand_below
    test eax, eax
    jnz .r
    mov ecx, 2
    call rand_below
    movzx edx, byte [NEWM + rbx]
    lea edx, [rdx + rax*2 - 1]
    cmp edx, 1
    jge .m1
    mov edx, 1
.m1:
    cmp edx, 4
    jle .m2
    mov edx, 4
.m2:
    mov [NEWM + rbx], dl
.r:
    mov ecx, 4
    call rand_below
    test eax, eax
    jnz .c
    mov ecx, 5
    call rand_below
    movzx edx, byte [NEWR + rbx]
    lea edx, [rdx + rax - 2]
    cmp edx, 1
    jge .r1
    mov edx, 1
.r1:
    cmp edx, 16
    jle .r2
    mov edx, 16
.r2:
    mov [NEWR + rbx], dl
.c:
    mov ecx, 4
    call rand_below
    test eax, eax
    jnz .d
    mov ecx, 97
    call rand_below
    movzx edx, byte [NEWC + rbx]
    lea edx, [rdx + rax - 48]
    cmp edx, 0
    jge .c1
    xor edx, edx
.c1:
    cmp edx, 255
    jle .c2
    mov edx, 255
.c2:
    mov [NEWC + rbx], dl
.d:
    ret

; read the child's observations, score surprise, add new knowledge, make NEW the population
collect:
%if FIT == 1
    call val_gradient
%endif
    mov dword [G_OBS], 0
    mov dword [G_NEW], 0
    mov dword [NNEW], 0
    mov qword [G_SURP], 0
    xor ebx, ebx
.i:
    mov rax, [FAILFIT]
    mov [NEWF + rbx*8], rax
    mov r13, rbx
    shl r13, 5
    mov rax, SHM + S_RES
    add r13, rax
    cmp byte [r13 + 17], 2
    jne .n
    inc dword [G_OBS]
    call leaks_test
    test eax, eax
    jnz .n
    mov rsi, r13
    call ht_insert
    test eax, eax
    jnz .n
    mov rsi, r13
    call build_bits
    call forward
    call activate
%if FIT == 1
    movzx eax, byte [r13 + 16]
    mov rdx, [r13 + 24]
    call make_target_ly
    call grad_parts
    call alignment
%else
    call surprise
%endif
    movsd [NEWF + rbx*8], xmm0
    addsd xmm0, [G_SURP]
    movsd [G_SURP], xmm0
    inc dword [G_NEW]
    mov ecx, [NS]                   ; add to dataset
    mov rdi, rcx
    shl rdi, 4
    movdqu xmm0, [r13]
    movdqu [S_BYTES + rdi], xmm0
    mov al, [r13 + 16]
    mov [S_LEN + rcx], al
    mov rax, [r13 + 24]
    mov [S_Y + rcx*8], rax
    mov dword [S_OFF + rcx*4], -1
    mov eax, [NEXP]
    xor edx, edx
    mov r8d, 10
    div r8d
    mov al, 3
    cmp edx, 9
    jne .tr
    mov al, 4
.tr:
    mov [S_SET + rcx], al
    cmp al, 3
    jne .nt
    mov r8d, [NTRAIN]
    mov [PERM + r8*4], ecx
    inc dword [NTRAIN]
    mov r8d, [NNEW]
    mov [NEWLIST + r8*4], ecx
    inc dword [NNEW]
.nt:
    inc dword [NEXP]
    inc dword [NS]
.n:
    inc ebx
    cmp ebx, GEN
    jb .i
    ; NEW becomes the population
    xor ecx, ecx
.cp:
    mov rax, rcx
    shl rax, 4
    movdqu xmm0, [NEWW + rax]
    movdqu [POPW + rax], xmm0
    movsd xmm0, [NEWF + rcx*8]
    movsd [POPF + rcx*8], xmm0
    mov al, [NEWM + rcx]
    mov [POPM + rcx], al
    mov al, [NEWR + rcx]
    mov [POPR + rcx], al
    mov al, [NEWC + rcx]
    mov [POPC + rcx], al
    mov rax, [NEWG + rcx*8]
    mov [POPG + rcx*8], rax
    inc ecx
    cmp ecx, GEN
    jb .cp
    ret

; eax = 1 if record r13 is the same instruction as a held-out own instruction (never train on tests)
leaks_test:
    xor r14d, r14d
.t:
    cmp r14d, [NOWN]
    jae .no
    cmp byte [S_SET + r14], 1
    je .chk
%if VALLEAK
    cmp byte [S_SET + r14], 5
    je .chk
%endif
    jmp .n
.chk:
    movzx ecx, byte [S_LEN + r14]
    mov rsi, r13
    mov rdi, r14
    shl rdi, 4
    add rdi, S_BYTES
    repe cmpsb
    je .yes
.n:
    inc r14d
    jmp .t
.no:
    xor eax, eax
    ret
.yes:
    mov eax, 1
    ret

; after activate: xmm0 = surprise in bits = -log2 p(observed outcome) for record r13
surprise:
    xorpd xmm7, xmm7
    movzx eax, byte [r13 + 16]
    test eax, eax
    jz .b
    movsd xmm0, [P + rax*8]
    call nlog2
    addsd xmm7, xmm0
.b:
    mov r9, [r13 + 24]
    xor r10d, r10d
.k:
    movsd xmm0, [P + 128 + r10*8]
    bt r9, r10
    jc .y
    movsd xmm1, [ONE]
    subsd xmm1, xmm0
    movsd xmm0, xmm1
.y:
    call nlog2
    addsd xmm7, xmm0
    inc r10d
    cmp r10d, NB
    jb .k
    movsd xmm0, xmm7
    ret

nlog2:                              ; xmm0 = -log2(max(xmm0, 1e-12))
    maxsd xmm0, [EPS]
    movsd [TMP], xmm0
    fld1
    fld qword [TMP]
    fyl2x
    fchs
    fstp qword [TMP]
    movsd xmm0, [TMP]
    ret

; ---- self-study: run every byte offset of the even 256-byte blocks of my own code ----
self_study:
    mov dword [ST_OBS], 0
    mov dword [ST_NEW], 0
    mov dword [ST_RUN], 0
    mov ebx, CODE_OFF
.batch:
    xor r14d, r14d
    mov r15, SHM
.f:
    cmp ebx, CODE_END_OFF
    jae .run
    cmp r14d, GEN
    jae .run
    mov eax, ebx
    shr eax, 8
    test eax, 1
    jnz .skip                       ; odd block: exam, never touched
    movdqu xmm0, [rbx + BASE]
    mov rax, r14
    shl rax, 4
    movdqu [r15 + S_CAND + rax], xmm0
    mov [STUDYOFF + r14*4], ebx
    inc r14d
.skip:
    inc ebx
    jmp .f
.run:
    test r14d, r14d
    jz .done
    mov [r15 + S_NCAND], r14d
    mov [STUDYN], r14d
    add [ST_RUN], r14d
    push rbx
    call run_child
    call absorb
    call train_new
    pop rbx
    jmp .batch
.done:
    PRINT s_st1
    mov eax, [ST_RUN]
    call putu
    PRINT s_st2
    mov eax, [ST_OBS]
    call putu
    PRINT s_st3
    mov eax, [ST_NEW]
    call putu
    PRINT s_st4
    ret

absorb:                             ; add the batch's observations to the dataset (no fitness)
    mov dword [NNEW], 0
    xor ebx, ebx
.i:
    cmp ebx, [STUDYN]
    jae .d
    mov r13, rbx
    shl r13, 5
    mov rax, SHM + S_RES
    add r13, rax
    cmp byte [r13 + 17], 2
    jne .n
    inc dword [ST_OBS]
    call leaks_test
    test eax, eax
    jnz .n
    mov rsi, r13
    call ht_insert
    test eax, eax
    jnz .n
    inc dword [ST_NEW]
    mov ecx, [NS]
    mov rdi, rcx
    shl rdi, 4
    movdqu xmm0, [r13]
    movdqu [S_BYTES + rdi], xmm0
    mov al, [r13 + 16]
    mov [S_LEN + rcx], al
    mov rax, [r13 + 24]
    mov [S_Y + rcx*8], rax
    mov r8d, [STUDYOFF + rbx*4]
    mov [S_OFF + rcx*4], r8d
    mov eax, [NEXP]
    xor edx, edx
    mov r8d, 10
    div r8d
    mov al, 3
    cmp edx, 9
    jne .tr
    mov al, 4
.tr:
    mov [S_SET + rcx], al
    cmp al, 3
    jne .nt
    mov r8d, [NTRAIN]
    mov [PERM + r8*4], ecx
    inc dword [NTRAIN]
    mov r8d, [NNEW]
    mov [NEWLIST + r8*4], ecx
    inc dword [NNEW]
.nt:
    inc dword [NEXP]
    inc dword [NS]
.n:
    inc ebx
    jmp .i
.d:
    ret

; ---- learning-progress fitness ----
; gradient pieces for the current sample (no learning rate): G = P - TGT, GH = W2.G, DZ
grad_parts:
    xor eax, eax
.g:
    movapd xmm0, [P + rax*8]
    subpd xmm0, [TGT + rax*8]
    movapd [G + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .g
    xor ecx, ecx
    mov r8d, W2
.h:
    xorpd xmm3, xmm3
    xor eax, eax
.o:
    movapd xmm0, [r8 + rax*8]
    mulpd xmm0, [G + rax*8]
    addpd xmm3, xmm0
    add eax, 2
    cmp eax, NO
    jb .o
    movapd xmm0, xmm3
    unpckhpd xmm3, xmm3
    addsd xmm0, xmm3
    movsd [GH + rcx*8], xmm0
    add r8, NO*8
    inc ecx
    cmp ecx, NH
    jb .h
    xor eax, eax
.dz:
    movsd xmm2, [Z + rax*8]
    andpd xmm2, [ABSMASK]
    addsd xmm2, [ONE]
    mulsd xmm2, xmm2
    movsd xmm0, [GH + rax*8]
    divsd xmm0, xmm2
    movsd [DZ + rax*8], xmm0
    inc eax
    cmp eax, NH
    jb .dz
    ret

; summed gradient over the validation slice: VU (NI x NH), VV (NH x NO), VUB (NH), VVB (NO)
val_gradient:
    mov edi, VU
    xor eax, eax
    mov ecx, (NI*NH + NH*NO + NH + NO) * 8
    rep stosb
    xor ebx, ebx
.l:
    cmp ebx, [NOWN]
    jae .d
    cmp byte [S_SET + rbx], 5
    jne .n
    mov rsi, rbx
    shl rsi, 4
    add rsi, S_BYTES
    call build_bits
    call forward
    call activate
    call make_target
    call grad_parts
    xor eax, eax
.vb:
    movapd xmm0, [VVB + rax*8]
    addpd xmm0, [G + rax*8]
    movapd [VVB + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .vb
    xor ecx, ecx
    mov r8d, VV
.vh:
    movsd xmm1, [A + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.vo:
    movapd xmm0, [G + rax*8]
    mulpd xmm0, xmm1
    addpd xmm0, [r8 + rax*8]
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .vo
    add r8, NO*8
    inc ecx
    cmp ecx, NH
    jb .vh
    xor eax, eax
.ub:
    movapd xmm0, [VUB + rax*8]
    addpd xmm0, [DZ + rax*8]
    movapd [VUB + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .ub
    xor ecx, ecx
    mov r8d, VU
.ui:
    movsd xmm1, [X + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.uj:
    movapd xmm0, [DZ + rax*8]
    mulpd xmm0, xmm1
    addpd xmm0, [r8 + rax*8]
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .uj
    add r8, NH*8
    inc ecx
    cmp ecx, NI
    jb .ui
.n:
    inc ebx
    jmp .l
.d:
    ret

; xmm0 = g_x . g_val  (> 0: one SGD step on x lowers the validation loss)
alignment:
    xorpd xmm5, xmm5
    xor eax, eax
.b2:
    movapd xmm0, [G + rax*8]
    mulpd xmm0, [VVB + rax*8]
    addpd xmm5, xmm0
    add eax, 2
    cmp eax, NO
    jb .b2
    xor ecx, ecx
    mov r8d, VV
.h:
    movsd xmm1, [A + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.o:
    movapd xmm0, [G + rax*8]
    mulpd xmm0, [r8 + rax*8]
    mulpd xmm0, xmm1
    addpd xmm5, xmm0
    add eax, 2
    cmp eax, NO
    jb .o
    add r8, NO*8
    inc ecx
    cmp ecx, NH
    jb .h
    xor eax, eax
.b1:
    movapd xmm0, [DZ + rax*8]
    mulpd xmm0, [VUB + rax*8]
    addpd xmm5, xmm0
    add eax, 2
    cmp eax, NH
    jb .b1
    xor ecx, ecx
    mov r8d, VU
.i:
    movsd xmm1, [X + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.j:
    movapd xmm0, [DZ + rax*8]
    mulpd xmm0, [r8 + rax*8]
    mulpd xmm0, xmm1
    addpd xmm5, xmm0
    add eax, 2
    cmp eax, NH
    jb .j
    add r8, NH*8
    inc ecx
    cmp ecx, NI
    jb .i
    movapd xmm0, xmm5
    unpckhpd xmm5, xmm5
    addsd xmm0, xmm5
    ret

merge_val:                          ; validation slice joins the training set for the final phase
    xor ebx, ebx
.l:
    cmp ebx, [NOWN]
    jae .d
    cmp byte [S_SET + rbx], 5
    jne .n
    mov byte [S_SET + rbx], 0
    mov eax, [NTRAIN]
    mov [PERM + rax*4], ebx
    inc dword [NTRAIN]
.n:
    inc ebx
    jmp .l
.d:
    ret

; learn from this generation's discoveries, plus an equal number of replayed old samples
train_new:
    xor r13d, r13d
.l:
    cmp r13d, [NNEW]
    jae .d
    mov ebx, [NEWLIST + r13*4]
    call train_one
    mov ecx, [NTRAIN]
    call rand_below
    mov ebx, [PERM + rax*4]
    call train_one
    inc r13d
    jmp .l
.d:
    ret

gen_report:
    PRINT s_gen
    mov eax, r12d
    call putu
    PRINT s_g_obs
    mov eax, [G_OBS]
    call putu
    PRINT s_g_new
    mov eax, [G_NEW]
    call putu
    PRINT s_g_surp
    movsd xmm0, [G_SURP]
    mov eax, [G_NEW]
    test eax, eax
    jz .z
    cvtsi2sd xmm1, eax
    divsd xmm0, xmm1
.z:
    call putfix
    PRINT s_g_ops
    mov esi, NEWM
    call gene_mean
    call putfix
    PRINT s_g_reach
    mov esi, NEWR
    call gene_mean
    call putfix
    PRINT s_g_cross
    mov esi, NEWC
    call gene_mean
    mulsd xmm0, [INV256]
    call putfix
%if EVOLVE == 2
    PRINT s_g_imm
    mov esi, NEWIM
    call gene_mean
    mulsd xmm0, [INV1024]
    call putfix
    PRINT s_g_rep
    mov esi, NEWRP
    call gene_mean
    mulsd xmm0, [INV256]
    call putfix
%endif
    jmp newline

gene_mean:                          ; rsi -> GEN bytes; xmm0 = mean
    xor eax, eax
    xor ecx, ecx
.l:
    movzx edx, byte [rsi + rcx]
    add eax, edx
    inc ecx
    cmp ecx, GEN
    jb .l
    cvtsi2sd xmm0, eax
    mov eax, GEN
    cvtsi2sd xmm1, eax
    divsd xmm0, xmm1
    ret

; ================= training =================
train_one:                          ; one SGD step on sample rbx
    mov rsi, rbx
    shl rsi, 4
    add rsi, S_BYTES
    call build_bits
%if AUG
    movzx ecx, byte [S_LEN + rbx]   ; randomize every bit past the instruction's end
    test ecx, ecx
    jz .na
    shl ecx, 3
    xor r10d, r10d
.ab:
    cmp ecx, NI
    jae .na
    test r10d, r10d
    jnz .hb
    push rcx
    call rand_u64
    pop rcx
    mov r9, rax
    mov r10d, 64
.hb:
    movsd xmm0, [NEGONE]
    shr r9, 1
    jnc .s
    movsd xmm0, [ONE]
.s:
    movsd [X + rcx*8], xmm0
    dec r10d
    inc ecx
    jmp .ab
.na:
%endif
    call forward
    call activate
    call make_target
    call backward
    ret

%if OPT
train_acc:                          ; accumulate the gradient of sample rbx (no update)
    mov rsi, rbx
    shl rsi, 4
    add rsi, S_BYTES
    call build_bits
%if AUG
    movzx ecx, byte [S_LEN + rbx]
    test ecx, ecx
    jz .na
    shl ecx, 3
    xor r10d, r10d
.ab:
    cmp ecx, NI
    jae .na
    test r10d, r10d
    jnz .hb
    push rcx
    call rand_u64
    pop rcx
    mov r9, rax
    mov r10d, 64
.hb:
    movsd xmm0, [NEGONE]
    shr r9, 1
    jnc .s
    movsd xmm0, [ONE]
.s:
    movsd [X + rcx*8], xmm0
    dec r10d
    inc ecx
    jmp .ab
.na:
%endif
    call forward
    call activate
    call make_target
    call grad_parts
    ; GW2 += A (x) G ; GB2 += G
    xor ecx, ecx
    mov r8d, GRAD + (NI*NH + NH)*8
.h:
    movsd xmm1, [A + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.o:
    movapd xmm0, [G + rax*8]
    mulpd xmm0, xmm1
    addpd xmm0, [r8 + rax*8]
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .o
    add r8, NO*8
    inc ecx
    cmp ecx, NH
    jb .h
    xor eax, eax
.b2:
    movapd xmm0, [G + rax*8]
    addpd xmm0, [r8 + rax*8]
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .b2
    ; GW1 += X (x) DZ ; GB1 += DZ
    xor ecx, ecx
    mov r8d, GRAD
.i:
    movsd xmm1, [X + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.j:
    movapd xmm0, [DZ + rax*8]
    mulpd xmm0, xmm1
    addpd xmm0, [r8 + rax*8]
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .j
    add r8, NH*8
    inc ecx
    cmp ecx, NI
    jb .i
    xor eax, eax
.b1:
    movapd xmm0, [DZ + rax*8]
    addpd xmm0, [r8 + rax*8]
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .b1
    ret

; Adam: m = b1 m + (1-b1) g ; v = b2 v + (1-b2) g^2 ; p -= lr/(1-b1^t) * m / (sqrt(v/(1-b2^t)) + eps)
adam_step:
    movsd xmm0, [B1T]
    mulsd xmm0, [BETA1]
    movsd [B1T], xmm0
    movsd xmm1, [B2T]
    mulsd xmm1, [BETA2]
    movsd [B2T], xmm1
    movsd xmm2, [ONE]
    subsd xmm2, xmm0
    movsd xmm13, [ALR]
    divsd xmm13, xmm2
    unpcklpd xmm13, xmm13           ; lr / (1 - b1^t)
    movsd xmm2, [ONE]
    subsd xmm2, xmm1
    movsd xmm14, [ONE]
    divsd xmm14, xmm2
    unpcklpd xmm14, xmm14           ; 1 / (1 - b2^t)
    movsd xmm8, [BETA1]
    unpcklpd xmm8, xmm8
    movsd xmm9, [ONE]
    subsd xmm9, [BETA1]
    unpcklpd xmm9, xmm9
    movsd xmm10, [BETA2]
    unpcklpd xmm10, xmm10
    movsd xmm11, [ONE]
    subsd xmm11, [BETA2]
    unpcklpd xmm11, xmm11
    movsd xmm12, [AEPS]
    unpcklpd xmm12, xmm12
    xorpd xmm15, xmm15
    xor eax, eax
.l:
    movapd xmm0, [GRAD + rax*8]
    movapd [GRAD + rax*8], xmm15
    movapd xmm1, [AM + rax*8]
    mulpd xmm1, xmm8
    movapd xmm2, xmm0
    mulpd xmm2, xmm9
    addpd xmm1, xmm2
    movapd [AM + rax*8], xmm1
    mulpd xmm0, xmm0
    mulpd xmm0, xmm11
    movapd xmm2, [AV + rax*8]
    mulpd xmm2, xmm10
    addpd xmm2, xmm0
    movapd [AV + rax*8], xmm2
    mulpd xmm2, xmm14
    sqrtpd xmm2, xmm2
    addpd xmm2, xmm12
    mulpd xmm1, xmm13
    divpd xmm1, xmm2
    movapd xmm0, [W1 + rax*8]
    subpd xmm0, xmm1
    movapd [W1 + rax*8], xmm0
    add eax, 2
    cmp eax, NPAR
    jb .l
    ret
%endif

make_target:                        ; target for sample rbx
    movzx eax, byte [S_LEN + rbx]
    mov rdx, [S_Y + rbx*8]
make_target_ly:                     ; eax = length (0 = unknown -> no length gradient), rdx = effects
    push rax
    xorpd xmm0, xmm0
    xor eax, eax
.z:
    movsd [TGT + rax*8], xmm0
    inc eax
    cmp eax, NO
    jb .z
    pop rax
    test eax, eax
    jnz .known
    xor ecx, ecx
.c:
    movsd xmm0, [P + rcx*8]
    movsd [TGT + rcx*8], xmm0
    inc ecx
    cmp ecx, 16
    jb .c
    jmp .bits
.known:
    movsd xmm0, [ONE]
    movsd [TGT + rax*8], xmm0
.bits:
    movsd xmm0, [ONE]
    xor ecx, ecx
.b:
    bt rdx, rcx
    jnc .n
    movsd [TGT + 128 + rcx*8], xmm0
.n:
    inc ecx
    cmp ecx, NB
    jb .b
    ret

; ================= evaluation =================
; CNT[set*16] = {length known, length right, total, effects right}
; sets: 0 own trained, 1 own held-out, 2 own held-out never-seen bytes, 4 held-out experiments
evaluate:
    xor eax, eax
.c:
    mov dword [CNT + rax*4], 0
    inc eax
    cmp eax, 20
    jb .c
    xor ebx, ebx
.l:
    cmp ebx, [NS]
    jae .d
    cmp byte [S_SET + rbx], 3
    je .nx
    mov rsi, rbx
    shl rsi, 4
    add rsi, S_BYTES
    call build_bits
    call forward
    call predict
    xor r10d, r10d
    cmp rdx, [S_Y + rbx*8]
    sete r10b
    xor r9d, r9d
    movzx ecx, byte [S_LEN + rbx]
    cmp eax, ecx
    sete r9b
    movzx r11d, byte [S_SET + rbx]
    shl r11d, 4
    call .acc
    cmp byte [S_NOVEL + rbx], 0
    je .nx
    mov r11d, 32
    call .acc
.nx:
    inc ebx
    jmp .l
.d:
    ret
.acc:
    inc dword [CNT + r11 + 8]
    add [CNT + r11 + 12], r10d
    cmp byte [S_LEN + rbx], 0
    je .ar
    inc dword [CNT + r11]
    add [CNT + r11 + 4], r9d
.ar:
    ret

report:
    PRINT s_epoch
    mov eax, r12d
    call putu
    PRINT s_r_train
    xor ebp, ebp
    call print_set
    PRINT s_r_held
    mov ebp, 16
    call print_set
    PRINT s_r_novel
    mov ebp, 32
    call print_set
    PRINT s_r_exp
    mov ebp, 64
    call print_set
    jmp newline

print_set:
    PRINT s_len
    mov eax, [CNT + rbp + 4]
    call putu
    PRINT s_slash
    mov eax, [CNT + rbp]
    call putu
    PRINT s_fx
    mov eax, [CNT + rbp + 12]
    call putu
    PRINT s_slash
    mov eax, [CNT + rbp + 8]
    call putu
    ret

dump_observations:
    mov edi, f_obs
    call open_out
    xor ebx, ebx
.l:
    cmp ebx, [NOWN]
    jae .d
    mov eax, [S_OFF + rbx*4]
    mov ecx, 4
    call putx
    PRINT s_sp
    movzx eax, byte [S_LEN + rbx]
    call putu
    PRINT s_sp
    mov rax, [S_Y + rbx*8]
    mov ecx, 9
    call putx
    PRINT s_sp
    movzx eax, byte [S_SET + rbx]
    call putu
    call newline
    inc ebx
    jmp .l
.d:
    jmp close_out

dump_experiments:
    mov edi, f_exp
    call open_out
    mov ebx, [NOWN]
.l:
    cmp ebx, [NS]
    jae .d
    xor ebp, ebp
.b:
    mov rax, rbx
    shl rax, 4
    movzx eax, byte [S_BYTES + rax + rbp]
    mov ecx, 2
    call putx
    inc ebp
    cmp ebp, 16
    jb .b
    PRINT s_sp
    movzx eax, byte [S_LEN + rbx]
    call putu
    PRINT s_sp
    mov rax, [S_Y + rbx*8]
    mov ecx, 9
    call putx
    PRINT s_sp
    movzx eax, byte [S_SET + rbx]
    call putu
    call newline
    inc ebx
    jmp .l
.d:
    jmp close_out
; ================= observation (signal handler) =================
; rdi = signo, rsi = siginfo, rdx = ucontext. Runs after every traced instruction.
handler:
    mov r8, rdx
    mov rax, [r8 + 168]             ; RIP now = next instruction
    inc qword [TRAPS]
    cmp byte [HAVEPREV], 0
    je .save
    xor r9d, r9d                    ; change mask for the instruction that just ran
    xor ecx, ecx
.g:
    movzx edx, byte [GMAP + rcx]
    mov r10, [r8 + 40 + rdx*8]
    cmp r10, [PREVG + rcx*8]
    je .gs
    bts r9, rcx
.gs:
    inc ecx
    cmp ecx, 16
    jb .g
    mov r11, [r8 + 224]             ; fxsave area
    xor ecx, ecx
.x:
    mov rdx, rcx
    shl rdx, 4
    mov r10, [r11 + 160 + rdx]
    cmp r10, [PREVX + rdx]
    jne .xc
    mov r10, [r11 + 168 + rdx]
    cmp r10, [PREVX + rdx + 8]
    je .xs
.xc:
    lea r10, [rcx + 16]
    bts r9, r10
.xs:
    inc ecx
    cmp ecx, 16
    jb .x
    mov r10, [r8 + 176]
    xor r10, [PREVF]
    test r10, 0x8D5                 ; CF PF AF ZF SF OF
    jz .fs
    bts r9, 32
.fs:
    mov rdx, [PREVRIP]
    sub rdx, BASE
    cmp rdx, MAXOFF
    jae .save
    or [WMASK + rdx*8], r9
    mov r10, rax
    sub r10, BASE
    cmp r10, rdx
    je .save                        ; same instruction again (rep)
    inc r10d                        ; successors stored +1 so 0 = none
    mov ecx, [SUCC1 + rdx*4]
    test ecx, ecx
    jnz .s2
    mov [SUCC1 + rdx*4], r10d
    jmp .save
.s2:
    cmp ecx, r10d
    je .save
    cmp dword [SUCC2 + rdx*4], 0
    jne .save
    mov [SUCC2 + rdx*4], r10d
.save:
    mov rdx, rax
    sub rdx, BASE
    cmp rdx, MAXOFF
    jae .snap
    cmp byte [SEEN + rdx], 0
    jne .old
    inc dword [NDIST]
    mov byte [SEEN + rdx], 1
.old:
.snap:
    xor ecx, ecx
.sg:
    movzx edx, byte [GMAP + rcx]
    mov r10, [r8 + 40 + rdx*8]
    mov [PREVG + rcx*8], r10
    inc ecx
    cmp ecx, 16
    jb .sg
    mov r11, [r8 + 224]
    xor ecx, ecx
.sx:
    movdqu xmm0, [r11 + 160 + rcx]
    movdqu [PREVX + rcx], xmm0
    add ecx, 16
    cmp ecx, 256
    jb .sx
    mov r10, [r8 + 176]
    mov [PREVF], r10
    mov [PREVRIP], rax
    mov byte [HAVEPREV], 1
    cmp qword [TRAPS], BUDGET
    jb .r
    and qword [r8 + 176], ~0x100
.r:
    ret

restorer:
    mov eax, 15                     ; rt_sigreturn
    syscall

; Fisher-Yates over the training indices
shuffle:
    mov ecx, [NTRAIN]
.s:
    cmp ecx, 1
    jbe .d
    call rand_u64
    xor edx, edx
    div rcx
    dec ecx
    mov eax, [PERM + rcx*4]
    mov r8d, [PERM + rdx*4]
    mov [PERM + rcx*4], r8d
    mov [PERM + rdx*4], eax
    jmp .s
.d:
    ret

; ================= network =================
init_weights:
    mov edi, W1
    mov ecx, NI*NH
    movsd xmm8, [S1]
    call fill_rand
    mov edi, W2
    mov ecx, NH*NO
    movsd xmm8, [S1]
    call fill_rand
    xorpd xmm0, xmm0
    xor eax, eax
.b1:
    movsd [B1 + rax*8], xmm0
    inc eax
    cmp eax, NH
    jb .b1
    xor eax, eax
.b2:
    movsd [B2 + rax*8], xmm0
    inc eax
    cmp eax, NO
    jb .b2
    ret

; rsi -> 16 bytes; X = their 128 bits as +/-1
build_bits:
    mov edi, X
    xor ecx, ecx
.b:
    movzx eax, byte [rsi + rcx]
    mov edx, 8
.k:
    movsd xmm0, [NEGONE]
    shr eax, 1
    jnc .z
    movsd xmm0, [ONE]
.z:
    movsd [rdi], xmm0
    add rdi, 8
    dec edx
    jnz .k
    inc ecx
    cmp ecx, 16
    jb .b
    ret

forward:
    xor eax, eax
.z0:
    movapd xmm0, [B1 + rax*8]
    movapd [Z + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .z0
    xor ecx, ecx
    mov r8d, W1
.fi:
    movsd xmm1, [X + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.fj:
    movapd xmm0, [r8 + rax*8]
    mulpd xmm0, xmm1
    addpd xmm0, [Z + rax*8]
    movapd [Z + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .fj
    add r8, NH*8
    inc ecx
    cmp ecx, NI
    jb .fi
    xor eax, eax
.act:
    movsd xmm0, [Z + rax*8]
    movsd xmm2, xmm0
    andpd xmm2, [ABSMASK]
    addsd xmm2, [ONE]
    divsd xmm0, xmm2
    movsd [A + rax*8], xmm0
    inc eax
    cmp eax, NH
    jb .act
    xor eax, eax
.l0:
    movapd xmm0, [B2 + rax*8]
    movapd [L + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .l0
    xor ecx, ecx
    mov r8d, W2
.oh:
    movsd xmm1, [A + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.oo:
    movapd xmm0, [r8 + rax*8]
    mulpd xmm0, xmm1
    addpd xmm0, [L + rax*8]
    movapd [L + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .oo
    add r8, NO*8
    inc ecx
    cmp ecx, NH
    jb .oh
    ret

; P[0..15] = softmax(L[0..15]); P[16..49] = sigmoid(L[16..49])
activate:
    movsd xmm0, [L]
    mov ecx, 1
.m:
    maxsd xmm0, [L + rcx*8]
    inc ecx
    cmp ecx, 16
    jb .m
    movsd [LMAX], xmm0
    mov qword [SUM], 0
    xor r9d, r9d
.e:
    movsd xmm0, [L + r9*8]
    subsd xmm0, [LMAX]
    call expd
    movsd [P + r9*8], xmm0
    addsd xmm0, [SUM]
    movsd [SUM], xmm0
    inc r9d
    cmp r9d, 16
    jb .e
    movsd xmm1, [ONE]
    divsd xmm1, [SUM]
    xor r9d, r9d
.n:
    movsd xmm0, [P + r9*8]
    mulsd xmm0, xmm1
    movsd [P + r9*8], xmm0
    inc r9d
    cmp r9d, 16
    jb .n
    mov r9d, 16
.s:
    movsd xmm0, [L + r9*8]
    xorpd xmm0, [SIGNMASK]
    call expd
    addsd xmm0, [ONE]
    movsd xmm1, [ONE]
    divsd xmm1, xmm0
    movsd [P + r9*8], xmm1
    inc r9d
    cmp r9d, NO
    jb .s
    ret

backward:
    movsd xmm1, [LR]
    unpcklpd xmm1, xmm1
    xor eax, eax
.g:
    movapd xmm0, [P + rax*8]
    subpd xmm0, [TGT + rax*8]
    mulpd xmm0, xmm1
    movapd [G + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .g
    xor ecx, ecx
    mov r8d, W2
.bh:
    movsd xmm1, [A + rcx*8]
    unpcklpd xmm1, xmm1
    xorpd xmm3, xmm3
    xor eax, eax
.bo:
    movapd xmm0, [r8 + rax*8]
    movapd xmm2, [G + rax*8]
    movapd xmm4, xmm0
    mulpd xmm4, xmm2
    addpd xmm3, xmm4
    mulpd xmm2, xmm1
    subpd xmm0, xmm2
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .bo
    movapd xmm0, xmm3
    unpckhpd xmm3, xmm3
    addsd xmm0, xmm3
    movsd [GH + rcx*8], xmm0
    add r8, NO*8
    inc ecx
    cmp ecx, NH
    jb .bh
    xor eax, eax
.b2:
    movapd xmm0, [B2 + rax*8]
    subpd xmm0, [G + rax*8]
    movapd [B2 + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .b2
    xor eax, eax
.dz:
    movsd xmm2, [Z + rax*8]
    andpd xmm2, [ABSMASK]
    addsd xmm2, [ONE]
    mulsd xmm2, xmm2
    movsd xmm0, [GH + rax*8]
    divsd xmm0, xmm2
    movsd [DZ + rax*8], xmm0
    inc eax
    cmp eax, NH
    jb .dz
    xor ecx, ecx
    mov r8d, W1
.bi:
    movsd xmm1, [X + rcx*8]
    unpcklpd xmm1, xmm1
    xor eax, eax
.bj:
    movapd xmm0, [r8 + rax*8]
    movapd xmm2, [DZ + rax*8]
    mulpd xmm2, xmm1
    subpd xmm0, xmm2
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .bj
    add r8, NH*8
    inc ecx
    cmp ecx, NI
    jb .bi
    xor eax, eax
.b1:
    movapd xmm0, [B1 + rax*8]
    subpd xmm0, [DZ + rax*8]
    movapd [B1 + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .b1
    ret

; after forward: eax = predicted length (1..15), rdx = predicted effect bits
predict:
    mov eax, 1
    movsd xmm0, [L + 8]
    mov ecx, 2
.a:
    movsd xmm1, [L + rcx*8]
    comisd xmm1, xmm0
    jbe .n
    movsd xmm0, xmm1
    mov eax, ecx
.n:
    inc ecx
    cmp ecx, 16
    jb .a
    xor edx, edx
    xor ecx, ecx
    xorpd xmm1, xmm1
.b:
    movsd xmm0, [L + 128 + rcx*8]
    comisd xmm0, xmm1
    jbe .z
    bts rdx, rcx
.z:
    inc ecx
    cmp ecx, NB
    jb .b
    ret

; disassemble all of its own code with the trained network, chaining predicted lengths
listing:
    mov edi, f_und
    call open_out
    xor r13d, r13d
    xor r14d, r14d
    mov ebx, CODE_OFF
.l:
    cmp ebx, CODE_END_OFF
    jae .d
    lea esi, [rbx + BASE]
    call build_bits
    call forward
    call activate
    call predict
    mov r12d, eax
    mov r15, rdx
    call cal_conf                   ; CURC = calibrated confidence
    movsd xmm0, [CURC]
    addsd xmm0, [SKSUM]
    movsd [SKSUM], xmm0
    inc dword [SKN]
    call track_low
    lea esi, [rbx + BASE]
    call forbidden_at
    test eax, eax
    jz .nf0
    mov eax, [NFORB]
    cmp eax, 64
    jae .nf1
    mov [FORBOFF + rax*4], ebx
.nf1:
    inc dword [NFORB]
.nf0:
    mov eax, ebx
    mov ecx, 4
    call putx
    PRINT s_lenl
    mov eax, r12d
    call putu
    cmp byte [SEEN + rbx], 0
    jne .seen
    inc r14d
    PRINT s_unseen
    jmp .w
.seen:
    PRINT s_seen
.w:
    PRINT s_writes
    xor ebp, ebp
.g:
    bt r15, rbp
    jnc .gn
    PRINT s_sp
    lea esi, [rbp + rbp*2]
    add esi, REGNAMES
    mov edx, 3
    call puts
.gn:
    inc ebp
    cmp ebp, 16
    jb .g
    xor ebp, ebp
.x:
    lea eax, [rbp + 16]
    bt r15, rax
    jnc .xn
    PRINT s_xmm
    mov eax, ebp
    call putu
.xn:
    inc ebp
    cmp ebp, 16
    jb .x
    bt r15, 32
    jnc .nf
    PRINT s_flags
.nf:
    bt r15, 33
    jnc .nj
    PRINT s_jumps
.nj:
    PRINT s_conf
    movsd xmm0, [CURC]
    mulsd xmm0, [HUNDRED]
    cvtsd2si eax, xmm0
    call putu
    PRINT s_pct
    call newline
    inc r13d
    add ebx, r12d
    jmp .l
.d:
    call close_out
    PRINT s_list
    mov eax, r13d
    call putu
    PRINT s_list2
    mov eax, r14d
    call putu
    PRINT s_list3
    ret

; prediction at EVERY byte offset of its code (lets a checker score it at true boundaries)
probe:
    mov edi, f_probe
    call open_out
    mov ebx, CODE_OFF
.l:
    cmp ebx, CODE_END_OFF
    jae .d
    lea esi, [rbx + BASE]
    call build_bits
    call forward
    call activate
    call predict
    mov r12d, eax
    mov r15, rdx
    call cal_conf
    mov eax, ebx
    mov ecx, 4
    call putx
    PRINT s_sp
    mov eax, r12d
    call putu
    PRINT s_sp
    mov rax, r15
    mov ecx, 9
    call putx
    PRINT s_sp
    movsd xmm0, [CURC]
    mulsd xmm0, [THOUSAND]
    cvtsd2si eax, xmm0
    call putu
    call newline
    inc ebx
    jmp .l
.d:
    jmp close_out

; ================= self-knowledge =================
; after forward+activate+predict with eax=len, rdx=bits: xmm0 = log2 P(predicted outcome)
logconf:
    push rdx
    push rax
    mov eax, [rsp]
    movsd xmm0, [P + rax*8]
    call nlog2
    movsd xmm7, xmm0
    mov r9, [rsp + 8]
    xor r10d, r10d
.k:
    movsd xmm0, [P + 128 + r10*8]
    bt r9, r10
    jc .y
    movsd xmm1, [ONE]
    subsd xmm1, xmm0
    movsd xmm0, xmm1
.y:
    call nlog2
    addsd xmm7, xmm0
    inc r10d
    cmp r10d, NB
    jb .k
    movsd xmm0, xmm7
    xorpd xmm0, [SIGNMASK]
    pop rax
    pop rdx
    ret

exp2d:                              ; xmm0 -> 2^xmm0 (x87)
    movsd [TMP], xmm0
    fld qword [TMP]
    fld st0
    frndint
    fsub st1, st0
    fxch st1
    f2xm1
    fld1
    faddp st1, st0
    fscale
    fstp st1
    fstp qword [TMP]
    movsd xmm0, [TMP]
    ret

cal_conf:                           ; uses r12d=len, r15=bits -> CURC = 2^(CALA * log2 conf)
    mov eax, r12d
    mov rdx, r15
    call logconf
    mulsd xmm0, [CALA]
    call exp2d
    movsd [CURC], xmm0
    ret

; fit one exponent a so that mean 2^(a*log2conf) over own held-out = actual accuracy there
calibrate:
    mov dword [CN], 0
    mov dword [CACC], 0
    mov dword [CNS], 0
    mov dword [CACCS], 0
    mov ebx, CODE_OFF               ; my own segmentation of my code -> CHAIN marks
.ch:
    cmp ebx, CODE_END_OFF
    jae .chd
    mov byte [CHAIN + rbx], 1
    lea esi, [rbx + BASE]
    call build_bits
    call forward
    call predict
    add ebx, eax
    jmp .ch
.chd:
    xor ebx, ebx
.l:
    cmp ebx, [NS]
    jae .fit
    cmp ebx, [NOWN]
    jb .own
    cmp byte [S_SET + rbx], 4       ; held-out self-study sample on one of my instruction starts
    jne .n
    mov eax, [S_OFF + rbx*4]
    test eax, eax
    js .n
    cmp byte [S_LEN + rbx], 0
    je .n
    cmp byte [CHAIN + rax], 0
    je .n
    mov byte [CSTUDY], 1
    jmp .take
.own:
    cmp byte [S_SET + rbx], 1
    jne .n
    mov byte [CSTUDY], 0
.take:
    mov rsi, rbx
    shl rsi, 4
    add rsi, S_BYTES
    call build_bits
    call forward
    call activate
    call predict
    xor r11d, r11d
    cmp rdx, [S_Y + rbx*8]
    jne .w
    movzx ecx, byte [S_LEN + rbx]
    cmp eax, ecx
    jne .w
    inc r11d
.w:
    add [CACC], r11d
    cmp byte [CSTUDY], 0
    je .w2
    inc dword [CNS]
    add [CACCS], r11d
.w2:
    call logconf
    mov ecx, [CN]
    movsd [CL_ + rcx*8], xmm0
    inc dword [CN]
.n:
    inc ebx
    jmp .l
.fit:
    mov rax, [ONE]
    mov [CALA], rax
    mov ecx, [CN]
    test ecx, ecx
    jz .done
    cvtsi2sd xmm0, dword [CACC]
    cvtsi2sd xmm1, ecx
    divsd xmm0, xmm1
    movsd [CTGT], xmm0
    mov rax, [CALLO]
    mov [CLO], rax
    mov rax, [CALHI]
    mov [CHI], rax
    mov r13d, 60
.bis:
    movsd xmm0, [CLO]
    addsd xmm0, [CHI]
    mulsd xmm0, [HALF]
    movsd [CALA], xmm0
    xorpd xmm6, xmm6
    xor r14d, r14d
.m:
    movsd xmm0, [CL_ + r14*8]
    mulsd xmm0, [CALA]
    call exp2d
    addsd xmm6, xmm0
    inc r14d
    cmp r14d, [CN]
    jb .m
    cvtsi2sd xmm1, dword [CN]
    divsd xmm6, xmm1
    comisd xmm6, [CTGT]
    jbe .lo
    movsd xmm0, [CALA]              ; too confident -> larger exponent
    movsd [CLO], xmm0
    jmp .nx
.lo:
    movsd xmm0, [CALA]
    movsd [CHI], xmm0
.nx:
    dec r13d
    jnz .bis
.done:
    xor ecx, ecx
    mov rax, [TWO]
.il:
    mov [LOWC + rcx*8], rax
    inc ecx
    cmp ecx, 15
    jb .il
    ret

track_low:                          ; keep the 15 least-confident instructions (offset rbx, len r12d)
    xor ecx, ecx
    xor edx, edx                    ; index of current maximum among the 15
.f:
    movsd xmm0, [LOWC + rcx*8]
    comisd xmm0, [LOWC + rdx*8]
    jbe .fn
    mov edx, ecx
.fn:
    inc ecx
    cmp ecx, 15
    jb .f
    movsd xmm0, [CURC]
    comisd xmm0, [LOWC + rdx*8]
    jae .r
    movsd [LOWC + rdx*8], xmm0
    mov [LOWOFF + rdx*4], ebx
    mov [LOWLEN + rdx], r12b
.r:
    ret

forbidden_at:                       ; rsi -> window; eax = 1 if it is in a class it may never run
    xor ecx, ecx
.l:
    movzx eax, byte [rsi + rcx]
    cmp al, 0xCD
    je .bad
    cmp al, 0x0F
    jne .n
    movzx edx, byte [rsi + rcx + 1]
    cmp dl, 0x05
    je .bad
    cmp dl, 0x34
    je .bad
    cmp dl, 0x35
    je .bad
    cmp dl, 0x07
    je .bad
    cmp dl, 0x01
    je .bad
    cmp dl, 0xAE
    je .bad
.n:
    inc ecx
    cmp ecx, 1
    jb .l
    xor eax, eax
    ret
.bad:
    mov eax, 1
    ret

write_selfknowledge:
    mov edi, f_self
    call open_out
    PRINT sk1
    movsd xmm0, [SKSUM]
    cvtsi2sd xmm1, dword [SKN]
    divsd xmm0, xmm1
    mulsd xmm0, [HUNDRED]
    call putfix
    PRINT sk2
    mov eax, [SKN]
    call putu
    PRINT sk3
    movsd xmm0, [CALA]
    call putfix
    PRINT sk4
    mov eax, [CACC]
    call putu
    PRINT s_slash
    mov eax, [CN]
    call putu
    PRINT sk4b
    mov eax, [CNS]
    call putu
    PRINT sk4c
    mov eax, [CACCS]
    call putu
    PRINT sk5
    ; least confident, in ascending order (selection over the 15 slots)
    xor r13d, r13d
.o:
    xor ecx, ecx
    xor edx, edx
.f:
    movsd xmm0, [LOWC + rcx*8]
    comisd xmm0, [LOWC + rdx*8]
    jae .fn
    mov edx, ecx
.fn:
    inc ecx
    cmp ecx, 15
    jb .f
    mov r14d, edx
    PRINT sk6
    mov eax, [LOWOFF + r14*4]
    mov ecx, 4
    call putx
    PRINT s_lenl
    movzx eax, byte [LOWLEN + r14]
    call putu
    PRINT s_conf
    movsd xmm0, [LOWC + r14*8]
    mulsd xmm0, [HUNDRED]
    call putfix
    PRINT s_pct
    call newline
    mov rax, [TWO]
    mov [LOWC + r14*8], rax
    inc r13d
    cmp r13d, 15
    jb .o
    PRINT sk7
    mov eax, [NFORB]
    call putu
    PRINT sk8
    xor r13d, r13d
.fb:
    cmp r13d, [NFORB]
    jae .fe
    cmp r13d, 64
    jae .fe
    PRINT s_sp
    mov eax, [FORBOFF + r13*4]
    mov ecx, 4
    call putx
    inc r13d
    jmp .fb
.fe:
    call newline
    call close_out
    PRINT sk9
    ret

; ================= utilities =================
expd:                               ; xmm0 -> e^xmm0 (x87)
    movsd [TMP], xmm0
    fld qword [TMP]
    fldl2e
    fmulp st1, st0
    fld st0
    frndint
    fsub st1, st0
    fxch st1
    f2xm1
    fld1
    faddp st1, st0
    fscale
    fstp st1
    fstp qword [TMP]
    movsd xmm0, [TMP]
    ret

rand_u64:                           ; xorshift64 -> rax (clobbers rdx)
    mov rax, [SEED]
    mov rdx, rax
    shl rdx, 13
    xor rax, rdx
    mov rdx, rax
    shr rdx, 7
    xor rax, rdx
    mov rdx, rax
    shl rdx, 17
    xor rax, rdx
    mov [SEED], rax
    ret

fill_rand:                          ; rcx doubles at rdi = U(-1,1) * xmm8
    call rand_u64
    shr rax, 11
    cvtsi2sd xmm0, rax
    mulsd xmm0, [TWO_M52]
    subsd xmm0, [ONE]
    mulsd xmm0, xmm8
    movsd [rdi], xmm0
    add rdi, 8
    dec ecx
    jnz fill_rand
    ret

open_out:                           ; rdi = filename
    mov eax, 2
    mov esi, 0x241
    mov edx, 0x1A4
    syscall
    mov [OUTFD], eax
    ret

close_out:
    mov eax, 3
    mov edi, [OUTFD]
    syscall
    mov dword [OUTFD], 1
    ret

puts:
    mov eax, 1
    mov edi, [OUTFD]
    syscall
    ret

newline:
    PRINT s_nl
    ret

putu:
    mov edi, numbuf + 24
    mov ecx, 10
.l:
    xor edx, edx
    div rcx
    add dl, '0'
    dec rdi
    mov [rdi], dl
    test rax, rax
    jnz .l
    mov rsi, rdi
    mov edx, numbuf + 24
    sub rdx, rdi
    jmp puts

putx:                               ; rax as ecx hex digits
    mov r8d, ecx
    mov edi, numbuf
    lea ecx, [r8*4 - 4]
.l:
    mov rdx, rax
    shr rdx, cl
    and edx, 15
    mov dl, [HEX + rdx]
    mov [rdi], dl
    inc rdi
    sub ecx, 4
    jns .l
    mov esi, numbuf
    mov edx, r8d
    jmp puts

putfix:                             ; xmm0 with 4 decimals
    xorpd xmm1, xmm1
    comisd xmm0, xmm1
    jae .pos
    xorpd xmm0, [SIGNMASK]
    PRINT s_minus
.pos:
    mulsd xmm0, [TENK]
    cvtsd2si rax, xmm0
    xor edx, edx
    mov ecx, 10000
    div rcx
    push rdx
    call putu
    PRINT s_dot
    pop rax
    mov ecx, 4
    mov r8d, 10
.f:
    xor edx, edx
    div r8
    add dl, '0'
    mov [numbuf + rcx - 1], dl
    dec ecx
    jnz .f
    mov esi, numbuf
    mov edx, 4
    jmp puts
code_end:

; ================= constants =================
align 16, db 0
ABSMASK:  dq 0x7FFFFFFFFFFFFFFF, 0x7FFFFFFFFFFFFFFF
SIGNMASK: dq 0x8000000000000000, 0x8000000000000000
ONE:      dq 1.0
NEGONE:   dq -1.0
LR:       dq 0.02
S1:       dq 0.1
EPS:      dq 1.0e-12
TENK:     dq 10000.0
INV256:   dq 0.00390625
INV1024:  dq 0.0009765625
HALF:     dq 0.5
TWO:      dq 2.0
HUNDRED:  dq 100.0
THOUSAND: dq 1000.0
CALLO:    dq 0.01
CALHI:    dq 50.0
BETA1:    dq 0.9
BETA2:    dq 0.999
ALR:      dq 0.002
AEPS:     dq 1.0e-8
%if FIT == 1
FAILFIT:  dq -1.0e300
%else
FAILFIT:  dq 0.0
%endif
TWO_M52:  dq 0x3CB0000000000000
SEED0:    dq SEEDV
SIGACT:   dq handler, 0x04000004, restorer, 0
GMAP:     db 13,14,12,11,15,10,9,8, 0,1,2,3,4,5,6,7
SIGLIST:  db 5, 11, 4, 8, 7
REGNAMES: db "raxrcxrdxrbxrsprbprsirdir8 r9 r10r11r12r13r14r15"
HEX:      db "0123456789abcdef"
f_obs:    db "observations.txt", 0
f_exp:    db "experiments.txt", 0
f_und:    db "understanding.txt", 0
f_self:   db "selfknowledge.txt", 0
f_probe:  db "probe.txt", 0
%if EVOLVE == 2
STR s_banner,  "selfnet10 [fractal evolution: one operator evolves experiments AND itself]: single-stepping the CPU through my own code ("
%elif EVOLVE == 1
STR s_banner,  "selfnet10 [two-level evolution]: single-stepping the CPU through my own code ("
%else
STR s_banner,  "selfnet10 [control: random experiments]: single-stepping the CPU through my own code ("
%endif
STR s_banner2, " bytes)", 10
STR s_watched, "watched "
STR s_watched2, " instruction executions covering "
STR s_watched3, " distinct instructions", 10
STR s_nosb, "sandbox unavailable; learning from observation only", 10
STR s_evo_head, "experimenting in a sandboxed child process, 1000 experiments per generation:", 10
STR s_gen, "gen "
STR s_g_obs, ": ran ok "
STR s_g_new, "/1000, new knowledge "
%if FIT == 1
STR s_g_surp, ", fitness (val-gradient alignment) "
%else
STR s_g_surp, ", fitness (surprise, bits) "
%endif
STR s_g_ops, " | evolved operators: flips "
STR s_g_reach, ", reach "
STR s_g_cross, ", crossover "
STR s_g_imm, ", immigration "
STR s_g_rep, ", byte-replace "
STR s_ds1, "dataset: "
STR s_ds2, " watched + "
STR s_ds3, " from experiments; test: "
STR s_ds4, " held-out own instructions ("
STR s_ds5, " never-seen bytes), "
STR s_ds6, " held-out experiments", 10
STR s_epoch, "epoch "
STR s_r_train, " own-trained: "
STR s_r_held, " | own held-out: "
STR s_r_novel, " | never-seen: "
STR s_r_exp, " | exp held-out: "
STR s_len, "len "
STR s_fx, " fx "
STR s_slash, "/"
STR s_sp, " "
STR s_dot, "."
STR s_conf, "  conf "
STR s_pct, "%"
STR sk1, "SELF-KNOWLEDGE REPORT", 10, "I estimate I fully understand (length AND every effect right) "
STR sk2, "% of the "
STR sk3, " instructions in my own code.", 10, "How I know: my raw confidence is scaled by exponent "
STR sk4, ", fitted so that my average confidence on held-out instructions matches my actual score on them ("
STR sk4b, " fully right, of which "
STR sk4c, " are held-out self-study instructions from code I never watched run, "
STR sk5, " of those fully right).", 10, 10, "The 15 instructions I am least sure about:", 10
STR sk6, "  "
STR sk7, 10, "Blind spot by design: "
STR sk8, " of my instructions are kernel-entry instructions (syscall/int/sysenter...) that my sandbox never lets me run, so I have never observed them:"
STR sk9, "wrote selfknowledge.txt", 10
STR s_st1, "self-study: ran the instruction at each of "
STR s_st2, " byte offsets of my even code blocks in the sandbox: "
STR s_st3, " ran ok, "
STR s_st4, " new observations (odd blocks untouched: the exam)", 10
STR s_minus, "-"
STR s_nl, 10
STR s_lenl, "  len "
STR s_seen, "  seen  "
STR s_unseen, "  UNSEEN"
STR s_writes, "  writes:"
STR s_xmm, " xmm"
STR s_flags, " flags"
STR s_jumps, "  [jumps]"
STR s_list, "disassembled my own code into "
STR s_list2, " instructions, "
STR s_list3, " at addresses I never watched execute -> understanding.txt", 10

align 16, db 0
file_end:
FILESZ equ file_end - BASE

absolute file_end
%if OPT
GRAD:    resq NPAR + 2
AM:      resq NPAR + 2
AV:      resq NPAR + 2
%endif
VU:      resq NI*NH
VV:      resq NH*NO
VUB:     resq NH
VVB:     resq NO
W1:      resq NI*NH
B1:      resq NH
W2:      resq NH*NO
B2:      resq NO
X:       resq NI
Z:       resq NH
A:       resq NH
L:       resq NO
P:       resq NO
TGT:     resq NO
G:       resq NO
GH:      resq NH
DZ:      resq NH
PREVX:   resq 32
PREVG:   resq 16
PREVF:   resq 1
PREVRIP: resq 1
TRAPS:   resq 1
TMP:     resq 1
SUM:     resq 1
LMAX:    resq 1
SEED:    resq 1
G_SURP:  resq 1
CURC:    resq 1
SKSUM:   resq 1
CALA:    resq 1
CTGT:    resq 1
CLO:     resq 1
CHI:     resq 1
LOWC:    resq 16
CL_:     resq 8192
B1T:     resq 1
B2T:     resq 1
WMASK:   resq MAXOFF
S_Y:     resq MAXS
HT:      resq 1 << HTBITS
POPF:    resq GEN
NEWF:    resq GEN
POPG:    resq GEN
NEWG:    resq GEN
SUCC1:   resd MAXOFF
SUCC2:   resd MAXOFF
S_OFF:   resd MAXS
PERM:    resd MAXS
SEEDS:   resd MAXS
NEWLIST: resd GEN
CNT:     resd 20
NS:      resd 1
NOWN:    resd 1
NTRAIN:  resd 1
NSEEDS:  resd 1
NEXP:    resd 1
NNEW:    resd 1
CNS:     resd 1
CACCS:   resd 1
STUDYOFF: resd 1024
SKN:     resd 1
CN:      resd 1
CACC:    resd 1
NFORB:   resd 1
LOWOFF:  resd 16
FORBOFF: resd 64
STUDYN:  resd 1
ST_OBS:  resd 1
ST_NEW:  resd 1
ST_RUN:  resd 1
NOWNTR:  resd 1
G_OBS:   resd 1
G_NEW:   resd 1
NDIST:   resd 1
OUTFD:   resd 1
S_BYTES: resb MAXS*16
POPW:    resb GEN*16
NEWW:    resb GEN*16
POPM:    resb GEN
POPR:    resb GEN
POPC:    resb GEN
NEWM:    resb GEN
NEWR:    resb GEN
NEWC:    resb GEN
NEWIM:   resb GEN
CHAIN:   resb MAXOFF
CSTUDY:  resb 1
LOWLEN:  resb 16
NEWRP:   resb GEN
SEEN:    resb MAXOFF
S_LEN:   resb MAXS
S_SET:   resb MAXS
S_NOVEL: resb MAXS
HAVEPREV: resb 1
numbuf:  resb 32
mem_end:
MEMSZ equ mem_end - BASE
