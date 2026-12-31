"""Othello rules, only used to make games and to score. Argot never sees a board."""
import numpy as np
D=[(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]
RAY=[[[ (r+k*a)*8+c+k*b for k in range(1,8) if 0<=r+k*a<8 and 0<=c+k*b<8] for a,b in D] for r in range(8) for c in range(8)]
SQ=[i for i in range(64) if i not in (27,28,35,36)]; TOK={s:i+1 for i,s in enumerate(SQ)}          # token 0 is padding, 1..60 the squares
def start():
    b=[0]*64; b[27]=b[36]=-1; b[28]=b[35]=1; return b            # 1 black, -1 white; black moves first
def flips(b,m,p):
    if b[m]: return []
    out=[]
    for ray in RAY[m]:
        run=[]
        for s in ray:
            if b[s]==-p: run.append(s)
            else:
                if b[s]==p: out+=run
                break
    return out
def legal(b,p): return [m for m in SQ if not b[m] and flips(b,m,p)]
def play(b,m,p):
    b=b[:]; f=flips(b,m,p); b[m]=p
    for s in f: b[s]=p
    return b
def game(rng,n=59):
    """Random legal game: squares played, and before each prediction the player to move and the board after every move. None if it ends early."""
    b=start(); p=1; mv=[]; who=[]; bs=[]
    for _ in range(n):
        L=legal(b,p)
        if not L:
            p=-p; L=legal(b,p)
            if not L: return None
        m=rng.choice(L); b=play(b,m,p); p=-p; mv.append(m)
        if not legal(b,p) and legal(b,-p): p=-p
        who.append(p); bs.append(b)
    return mv,who,bs
