; selfnet: a neural network in raw x86-64 machine code that learns its own machine code.
;
; At startup it reads its own executable image out of memory (0x400000 .. end of file),
; then trains a byte-level neural language model on it: given the previous K bytes and
; the position, predict the next byte. After every epoch it freezes its weights and tries
; to regenerate its entire executable from nothing, byte by byte, feeding its own
; predictions back in. When the regenerated image matches itself exactly it stops and
; writes the result to ./reborn, which is a working copy of this program.
;
; Model: 4-byte context -> 8-dim learned byte embeddings (32) + 12 position bits (+/-1)
;        -> 64 hidden units (softsign z/(1+|z|)) -> 256-way softmax.
; Training: online SGD on cross-entropy, float64 SSE2 (packed), exp/log2 via x87.
; No libc, no linker, no compiler: hand-written ELF header, Linux syscalls only.
;
; Build: nasm -f bin selfnet.asm -o selfnet && chmod +x selfnet

BITS 64
BASE    equ 0x400000
org BASE

K       equ 4               ; context bytes
D       equ 8               ; embedding width (D*8 = 64 bytes per row; code assumes this)
PB      equ 12              ; position bits (images up to 4096 bytes)
NI      equ K*D + PB        ; 44 network inputs
NH      equ 64              ; hidden units
NO      equ 256             ; output classes (bytes)
%ifndef MAXEP
%define MAXEP 300
%endif
%ifndef LRATE
%define LRATE 0.05
%endif

; ---------------- ELF header ----------------
ehdr:
    db 0x7F, "ELF", 2, 1, 1, 0
    times 8 db 0
    dw 2                            ; ET_EXEC
    dw 0x3E                         ; x86-64
    dd 1
    dq _start
    dq phdr - ehdr
    dq 0
    dd 0
    dw ehdrsize
    dw phdrsize
    dw 1
    dw 0, 0, 0
ehdrsize equ $ - ehdr

phdr:
    dd 1                            ; PT_LOAD
    dd 7                            ; RWX
    dq 0                            ; file offset
    dq BASE
    dq BASE
    dq N                            ; bytes in file
    dq memsize                      ; plus zeroed working memory
    dq 0x1000
phdrsize equ $ - phdr

; ---------------- main ----------------
_start:
    mov rax, [SEED0]
    mov [SEED], rax

    mov edi, E                      ; embeddings ~ U(-1,1)
    mov ecx, 256*D
    movsd xmm8, [ONE]
    call fill_rand
    mov edi, W1                     ; hidden weights ~ U(-0.3,0.3)
    mov ecx, NI*NH
    movsd xmm8, [S1]
    call fill_rand
    mov edi, W2                     ; output weights ~ U(-0.2,0.2)
    mov ecx, NH*NO
    movsd xmm8, [S2]
    call fill_rand

    ; copy own executable image (as loaded in memory) into the training buffer
    mov esi, BASE
    mov edi, PAD + K
    mov ecx, N
    rep movsb

    mov esi, s_intro
    mov edx, s_intro_len
    call puts
    mov eax, N
    call putu
    mov esi, s_intro2
    mov edx, s_intro2_len
    call puts

    xor r12d, r12d                  ; epoch
.epoch:
    inc r12d
    mov qword [LOSS], 0
    xor r13d, r13d                  ; byte position
.step:
    lea r14, [PAD + r13]            ; context pointer
    mov rsi, r14
    mov ecx, r13d
    call build_input
    call forward
    call softmax
    movzx r15d, byte [r14 + K]      ; target byte
    movsd xmm0, [G + r15*8]
    call log2d
    movsd xmm1, [LOSS]
    subsd xmm1, xmm0
    movsd [LOSS], xmm1
    call backward
    inc r13d
    cmp r13d, N
    jb .step

    call generate                   ; eax = bytes reproduced correctly
    mov [MATCH], eax

    mov esi, s_epoch
    mov edx, s_epoch_len
    call puts
    mov eax, r12d
    call putu
    mov esi, s_bits
    mov edx, s_bits_len
    call puts
    movsd xmm0, [LOSS]
    mov eax, N
    cvtsi2sd xmm1, eax
    divsd xmm0, xmm1
    call putfix
    mov esi, s_rebuilt
    mov edx, s_rebuilt_len
    call puts
    mov eax, [MATCH]
    call putu
    mov esi, s_slash
    mov edx, 1
    call puts
    mov eax, N
    call putu
    call newline

    cmp dword [MATCH], N
    je .done
    cmp r12d, MAXEP
    jb .epoch
    mov esi, s_fail
    mov edx, s_fail_len
    call puts
    jmp .write
.done:
    mov esi, s_ok
    mov edx, s_ok_len
    call puts
.write:
    mov eax, 2                      ; open("reborn", O_WRONLY|O_CREAT|O_TRUNC, 0755)
    mov edi, fname
    mov esi, 0x241
    mov edx, 0x1ED
    syscall
    test eax, eax
    js .exit
    mov ebx, eax
    mov eax, 1
    mov edi, ebx
    mov esi, GEN + K
    mov edx, N
    syscall
    mov eax, 3
    mov edi, ebx
    syscall
.exit:
    mov eax, 60
    xor edi, edi
    syscall

; ---------------- network ----------------

; rsi = context pointer (K bytes), ecx = position -> fills X[NI]
build_input:
    mov edi, X
    xor edx, edx
.bk:
    movzx eax, byte [rsi + rdx]
    shl eax, 6                      ; byte * D * 8
    lea r8, [E + rax]
    movapd xmm0, [r8]
    movapd [rdi], xmm0
    movapd xmm0, [r8 + 16]
    movapd [rdi + 16], xmm0
    movapd xmm0, [r8 + 32]
    movapd [rdi + 32], xmm0
    movapd xmm0, [r8 + 48]
    movapd [rdi + 48], xmm0
    add rdi, 64
    inc edx
    cmp edx, K
    jb .bk
    xor edx, edx
.pb:
    movsd xmm0, [NEGONE]
    bt ecx, edx
    jnc .s
    movsd xmm0, [ONE]
.s:
    movsd [rdi], xmm0
    add rdi, 8
    inc edx
    cmp edx, PB
    jb .pb
    ret

; X -> Z, A, L ; returns argmax(L) in eax, max logit in LMAX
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
    xor eax, eax
    movsd xmm0, [L]
    mov ecx, 1
.am:
    movsd xmm1, [L + rcx*8]
    comisd xmm1, xmm0
    jbe .nx
    movsd xmm0, xmm1
    mov eax, ecx
.nx:
    inc ecx
    cmp ecx, NO
    jb .am
    movsd [LMAX], xmm0
    ret

; L -> G = softmax(L)
softmax:
    mov qword [SUM], 0
    xor r9d, r9d
.se:
    movsd xmm0, [L + r9*8]
    subsd xmm0, [LMAX]
    call expd
    movsd [G + r9*8], xmm0
    addsd xmm0, [SUM]
    movsd [SUM], xmm0
    inc r9d
    cmp r9d, NO
    jb .se
    movsd xmm1, [ONE]
    divsd xmm1, [SUM]
    unpcklpd xmm1, xmm1
    xor eax, eax
.sn:
    movapd xmm0, [G + rax*8]
    mulpd xmm0, xmm1
    movapd [G + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .sn
    ret

; backprop + SGD update. r14 = context pointer, r15 = target byte
backward:
    movsd xmm0, [G + r15*8]
    subsd xmm0, [ONE]
    movsd [G + r15*8], xmm0         ; dLoss/dlogit = p - onehot
    movsd xmm1, [LR]
    unpcklpd xmm1, xmm1
    xor eax, eax
.g:
    movapd xmm0, [G + rax*8]
    mulpd xmm0, xmm1
    movapd [G + rax*8], xmm0
    add eax, 2
    cmp eax, NO
    jb .g
    ; output layer: GH = W2 . G (old weights), W2 -= A (x) G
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
    ; through softsign: DZ = GH / (1+|Z|)^2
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
    ; hidden layer: GX = W1 . DZ (old weights), W1 -= X (x) DZ
    xor ecx, ecx
    mov r8d, W1
.bi:
    movsd xmm1, [X + rcx*8]
    unpcklpd xmm1, xmm1
    xorpd xmm3, xmm3
    xor eax, eax
.bj:
    movapd xmm0, [r8 + rax*8]
    movapd xmm2, [DZ + rax*8]
    movapd xmm4, xmm0
    mulpd xmm4, xmm2
    addpd xmm3, xmm4
    mulpd xmm2, xmm1
    subpd xmm0, xmm2
    movapd [r8 + rax*8], xmm0
    add eax, 2
    cmp eax, NH
    jb .bj
    movapd xmm0, xmm3
    unpckhpd xmm3, xmm3
    addsd xmm0, xmm3
    movsd [GX + rcx*8], xmm0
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
    ; embeddings of the context bytes
    xor ecx, ecx
.ek:
    movzx eax, byte [r14 + rcx]
    shl eax, 6
    lea r8, [E + rax]
    mov edx, ecx
    shl edx, 6
    lea r9, [GX + rdx]
    movapd xmm0, [r8]
    subpd xmm0, [r9]
    movapd [r8], xmm0
    movapd xmm0, [r8 + 16]
    subpd xmm0, [r9 + 16]
    movapd [r8 + 16], xmm0
    movapd xmm0, [r8 + 32]
    subpd xmm0, [r9 + 32]
    movapd [r8 + 32], xmm0
    movapd xmm0, [r8 + 48]
    subpd xmm0, [r9 + 48]
    movapd [r8 + 48], xmm0
    inc ecx
    cmp ecx, K
    jb .ek
    ret

; frozen weights: regenerate the whole image from scratch, feeding predictions back in.
; returns eax = number of bytes that match the real image
generate:
    mov dword [MATCHC], 0
    xor r13d, r13d
.gl:
    lea r14, [GEN + r13]
    mov rsi, r14
    mov ecx, r13d
    call build_input
    call forward
    mov [r14 + K], al
    cmp al, [PAD + r13 + K]
    jne .ng
    inc dword [MATCHC]
.ng:
    inc r13d
    cmp r13d, N
    jb .gl
    mov eax, [MATCHC]
    ret

; ---------------- math ----------------

; xmm0 -> e^xmm0  (x87: 2^(x*log2 e) split into integer and fraction)
expd:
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

; xmm0 -> log2(xmm0)
log2d:
    movsd [TMP], xmm0
    fld1
    fld qword [TMP]
    fyl2x
    fstp qword [TMP]
    movsd xmm0, [TMP]
    ret

; xorshift64 -> xmm0 in [-1,1); preserves rcx, rdi
rand:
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
    shr rax, 11
    cvtsi2sd xmm0, rax
    mulsd xmm0, [TWO_M52]
    subsd xmm0, [ONE]
    ret

; fill rcx doubles at rdi with U(-1,1) * xmm8
fill_rand:
    call rand
    mulsd xmm0, xmm8
    movsd [rdi], xmm0
    add rdi, 8
    dec ecx
    jnz fill_rand
    ret

; ---------------- output ----------------
puts:
    mov eax, 1
    mov edi, 1
    syscall
    ret

newline:
    mov esi, s_nl
    mov edx, 1
    jmp puts

putu:
    mov edi, numbuf + 20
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
    mov edx, numbuf + 20
    sub rdx, rdi
    jmp puts

putfix:
    mulsd xmm0, [TENK]
    cvtsd2si rax, xmm0
    xor edx, edx
    mov ecx, 10000
    div rcx
    push rdx
    call putu
    mov esi, s_dot
    mov edx, 1
    call puts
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

; ---------------- constants (part of the image it learns) ----------------
align 16, db 0
ABSMASK: dq 0x7FFFFFFFFFFFFFFF, 0x7FFFFFFFFFFFFFFF
ONE:     dq 1.0
NEGONE:  dq -1.0
LR:      dq LRATE
S1:      dq 0.3
S2:      dq 0.2
TENK:    dq 10000.0
TWO_M52: dq 0x3CB0000000000000
SEED0:   dq 0x9E3779B97F4A7C15

s_intro:   db "selfnet: reading my own machine code (", 0
s_intro_len equ $ - s_intro - 1
s_intro2:  db " bytes) and learning it", 10
s_intro2_len equ $ - s_intro2
s_epoch:   db "epoch "
s_epoch_len equ $ - s_epoch
s_bits:    db "  bits/byte "
s_bits_len equ $ - s_bits
s_rebuilt: db "  rebuilt itself "
s_rebuilt_len equ $ - s_rebuilt
s_slash:   db "/"
s_ok:      db "perfect: I can rebuild my own executable byte-for-byte -> ./reborn", 10
s_ok_len equ $ - s_ok
s_fail:    db "did not fully converge; best attempt -> ./reborn", 10
s_fail_len equ $ - s_fail
s_dot:     db "."
s_nl:      db 10
fname:     db "reborn", 0

align 16, db 0
file_end:
N equ file_end - BASE

; ---------------- zeroed working memory (not in the file) ----------------
absolute file_end
E:      resq 256*D
W1:     resq NI*NH
B1:     resq NH
W2:     resq NH*NO
B2:     resq NO
X:      resq NI
Z:      resq NH
A:      resq NH
L:      resq NO
G:      resq NO
GH:     resq NH
DZ:     resq NH
GX:     resq NI
TMP:    resq 1
SUM:    resq 1
LMAX:   resq 1
LOSS:   resq 1
SEED:   resq 1
MATCH:  resd 1
MATCHC: resd 1
numbuf: resb 32
PAD:    resb 4096 + K
GEN:    resb 4096 + K
bss_end:
memsize equ bss_end - BASE
