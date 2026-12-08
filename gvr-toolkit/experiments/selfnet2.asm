; selfnet2: a neural network in raw x86-64 machine code that learns what its own
; instructions DO, by watching itself execute.
;
; 1. OBSERVE  It installs a SIGTRAP handler and sets the CPU trap flag, so the processor
;             stops after every single instruction. For each instruction it runs, the
;             handler records where it starts, which registers / xmm registers / flags it
;             changed, and whether control jumped elsewhere. The CPU is the only teacher.
; 2. LEARN    It trains a neural net that reads an instruction as 128 raw bits and predicts
;             its length plus its effects (16 GPRs, 16 xmm regs, flags, jumps).
; 3. PROVE    It reports accuracy on held-out instructions and on byte patterns it never
;             trained on, then disassembles ALL of its own code -- including the large part
;             it never watched execute -- and writes its analysis to understanding.txt.
;
; No libc, no linker, no compiler. Build: nasm -f bin selfnet2.asm -o selfnet2

BITS 64
BASE    equ 0x400000
org BASE

NI      equ 128                 ; 16 bytes x 8 bits
NH      equ 128                 ; hidden units
NO      equ 50                  ; 16 length logits + 34 effect logits
NB      equ 34                  ; effects: 0-15 GPR, 16-31 xmm, 32 flags, 33 jumps
MAXOFF  equ 8192
MAXI    equ 2048
BUDGET  equ 3000000             ; safety cap on traced instructions
EPOCHS  equ 200
REPORT  equ 25

%macro STR 2+
%1: db %2
%{1}_len equ $ - %1
%endmacro
%macro PRINT 1
    mov esi, %1
    mov edx, %{1}_len
    call puts
%endmacro

; ---------------- ELF header ----------------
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

    mov eax, 13                     ; rt_sigaction(SIGTRAP, &act, 0, 8)
    mov edi, 5
    mov esi, SIGACT
    xor edx, edx
    mov r10d, 8
    syscall

    pushfq                          ; ---- trap flag ON: CPU single-steps from here ----
    or qword [rsp], 0x100
    popfq

    PRINT s_banner                  ; traced workload: printing, init, a few training steps
    mov eax, CODE_END_OFF - CODE_OFF
    call putu
    PRINT s_banner2
    call init_weights
    mov dword [INS_OFF], CODE_OFF
    mov byte [INS_LEN], 3
    mov rax, 0x2AAAAAAAA
    mov [INS_Y], rax
    xor ebx, ebx
    mov r12d, 3
.warm:
    call train_one
    dec r12d
    jnz .warm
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
    call compute_novel
    call evaluate                   ; untrained pass, just to count the sets
    PRINT s_sets
    mov eax, [CNT]
    call putu
    PRINT s_sets2
    mov eax, [CNT + 12]
    call putu
    PRINT s_sets3
    mov eax, [CNT + 24]
    call putu
    PRINT s_sets4
    call dump_observations

    call init_weights
    xor r12d, r12d
.ep:
    inc r12d
    call shuffle
    xor r13d, r13d
.k:
    cmp r13d, [NTRAIN]
    jae .ke
    mov ebx, [PERM + r13*4]
    call train_one
    inc r13d
    jmp .k
.ke:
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

    call listing
    mov eax, 60
    xor edi, edi
    syscall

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

; ================= dataset =================
; consecutive observed starts a < b with b-a <= 15 give length(a) = b-a
build_dataset:
    mov dword [NINS], 0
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
    mov ecx, [NINS]
    mov [INS_OFF + rcx*4], r14d
    mov [INS_LEN + rcx], al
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
    mov [INS_Y + rcx*8], rdx
    mov r8d, ecx
    and r8d, 3
    cmp r8d, 3
    sete r8b
    mov [INS_SET + rcx], r8b
    test r8b, r8b
    jnz .t
    mov r9d, [NTRAIN]
    mov [PERM + r9*4], ecx
    inc dword [NTRAIN]
.t:
    inc dword [NINS]
.set:
    mov r14d, ebx
.n:
    inc ebx
    jmp .l
.d:
    ret

; held-out instruction is "novel" if its exact bytes never occur among training instructions
compute_novel:
    xor ebx, ebx
.i:
    cmp ebx, [NINS]
    jae .d
    mov byte [INS_NOVEL + rbx], 0
    cmp byte [INS_SET + rbx], 1
    jne .ni
    mov byte [INS_NOVEL + rbx], 1
    xor r14d, r14d
.j:
    cmp r14d, [NINS]
    jae .ni
    cmp byte [INS_SET + r14], 0
    jne .nj
    movzx ecx, byte [INS_LEN + rbx]
    cmp cl, [INS_LEN + r14]
    jne .nj
    mov esi, [INS_OFF + rbx*4]
    add esi, BASE
    mov edi, [INS_OFF + r14*4]
    add edi, BASE
    repe cmpsb
    jne .nj
    mov byte [INS_NOVEL + rbx], 0
    jmp .ni
.nj:
    inc r14d
    jmp .j
.ni:
    inc ebx
    jmp .i
.d:
    ret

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

; one SGD step on sample rbx
train_one:
    mov esi, [INS_OFF + rbx*4]
    add esi, BASE
    call build_bits
    call make_target
    call forward
    call activate
    call backward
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

make_target:
    xorpd xmm0, xmm0
    xor eax, eax
.z:
    movsd [TGT + rax*8], xmm0
    inc eax
    cmp eax, NO
    jb .z
    movsd xmm0, [ONE]
    movzx eax, byte [INS_LEN + rbx]
    movsd [TGT + rax*8], xmm0
    mov rdx, [INS_Y + rbx*8]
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

; ================= evaluation & reporting =================
; CNT[set] = {total, length right, effects all right}; sets: 0 train, 1 held-out, 2 held-out novel
evaluate:
    xor eax, eax
.c:
    mov dword [CNT + rax*4], 0
    inc eax
    cmp eax, 9
    jb .c
    xor ebx, ebx
.l:
    cmp ebx, [NINS]
    jae .d
    mov esi, [INS_OFF + rbx*4]
    add esi, BASE
    call build_bits
    call forward
    call predict
    xor r9d, r9d
    cmp al, [INS_LEN + rbx]
    sete r9b
    xor r10d, r10d
    cmp rdx, [INS_Y + rbx*8]
    sete r10b
    movzx ecx, byte [INS_SET + rbx]
    imul ecx, ecx, 12
    inc dword [CNT + rcx]
    add [CNT + rcx + 4], r9d
    add [CNT + rcx + 8], r10d
    cmp byte [INS_NOVEL + rbx], 0
    je .nx
    inc dword [CNT + 24]
    add [CNT + 28], r9d
    add [CNT + 32], r10d
.nx:
    inc ebx
    jmp .l
.d:
    ret

report:
    PRINT s_epoch
    mov eax, r12d
    call putu
    PRINT s_r_train
    xor ebp, ebp
    call print_set
    PRINT s_r_held
    mov ebp, 12
    call print_set
    PRINT s_r_novel
    mov ebp, 24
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
    mov eax, [CNT + rbp + 8]
    call putu
    PRINT s_slash
    mov eax, [CNT + rbp]
    call putu
    ret

; what the CPU taught it: offset, length, effect bits (hex)
dump_observations:
    mov edi, f_obs
    call open_out
    xor ebx, ebx
.l:
    cmp ebx, [NINS]
    jae .d
    mov eax, [INS_OFF + rbx*4]
    mov ecx, 4
    call putx
    PRINT s_sp
    movzx eax, byte [INS_LEN + rbx]
    call putu
    PRINT s_sp
    mov rax, [INS_Y + rbx*8]
    mov ecx, 9
    call putx
    PRINT s_sp
    movzx eax, byte [INS_SET + rbx]
    call putu
    call newline
    inc ebx
    jmp .l
.d:
    jmp close_out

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
    call predict
    mov r12d, eax
    mov r15, rdx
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
code_end:

; ================= constants =================
align 16, db 0
ABSMASK:  dq 0x7FFFFFFFFFFFFFFF, 0x7FFFFFFFFFFFFFFF
SIGNMASK: dq 0x8000000000000000, 0x8000000000000000
ONE:      dq 1.0
NEGONE:   dq -1.0
LR:       dq 0.02
S1:       dq 0.1
TWO_M52:  dq 0x3CB0000000000000
SEED0:    dq 0x9E3779B97F4A7C15
SIGACT:   dq handler, 0x04000004, restorer, 0    ; SA_SIGINFO | SA_RESTORER
GMAP:     db 13,14,12,11,15,10,9,8, 0,1,2,3,4,5,6,7  ; x86 reg number -> ucontext gregs
REGNAMES: db "raxrcxrdxrbxrsprbprsirdir8 r9 r10r11r12r13r14r15"
HEX:      db "0123456789abcdef"
f_obs:    db "observations.txt", 0
f_und:    db "understanding.txt", 0
STR s_banner,  "selfnet2: single-stepping the CPU through my own machine code ("
STR s_banner2, " bytes of code)", 10
STR s_watched, "watched "
STR s_watched2, " instruction executions covering "
STR s_watched3, " distinct instructions", 10
STR s_sets,  "dataset: "
STR s_sets2, " to learn from, "
STR s_sets3, " held out ("
STR s_sets4, " of them byte patterns it never trains on) -> observations.txt", 10
STR s_epoch, "epoch "
STR s_r_train, "  trained: "
STR s_r_held, "  | held-out: "
STR s_r_novel, "  | never-seen bytes: "
STR s_len, "len "
STR s_fx, " effects "
STR s_slash, "/"
STR s_sp, " "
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

; ================= working memory (zeroed, not in file) =================
absolute file_end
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
WMASK:   resq MAXOFF
INS_Y:   resq MAXI
SUCC1:   resd MAXOFF
SUCC2:   resd MAXOFF
INS_OFF: resd MAXI
PERM:    resd MAXI
CNT:     resd 9
NINS:    resd 1
NTRAIN:  resd 1
NDIST:   resd 1
OUTFD:   resd 1
SEEN:    resb MAXOFF
INS_LEN: resb MAXI
INS_SET: resb MAXI
INS_NOVEL: resb MAXI
HAVEPREV: resb 1
numbuf:  resb 32
mem_end:
MEMSZ equ mem_end - BASE
