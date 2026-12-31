"""Patch the model's rules one bug at a time. A patch replaces what the learned rule does in one situation only; everything else stays as the model has it."""
import numpy as np,torch,torch.nn.functional as F; from board import RAY; from lang13 import SQ_
KINDS=('near missed','far missed','false flips')
def flips_on(b,m):                                 # b: believed board from the mover's side (+1 mine, -1 yours). disc -> place in its line, 1 = next to the move
    o={}
    for ray in RAY[m]:
        r=[]
        for s in ray:
            if b[s]<0: r.append(s)
            else:
                if b[s]>0:
                    for j,a in enumerate(r): o[a]=j+1
                break
    return o
class Patched:
    def __init__(s,Q,kinds,far=3): s.Q,s.k,s.far=Q,set(kinds),far
    def step(s,r,x):
        n=s.Q.step(r,x).clone(); R=torch.sign(r).numpy().astype(int)
        for i in range(len(r)):
            m=int(SQ_[x[i]-1]); f=flips_on(R[i],m); sg=torch.sign(n[i])
            for a,j in f.items():
                if ('far missed' if j>=s.far else 'near missed') in s.k and sg[a]!=-1: n[i,a]=-n[i,a].abs().clamp(min=.97)          # after a capture the disc belongs to the player who just moved: yours, from the next player's side
            if 'false flips' in s.k:
                for a in np.where(R[i]<0)[0]:
                    if a not in f and sg[a]==-1: n[i,a]=n[i,a].abs().clamp(min=.97)
                for a in np.where(R[i]>0)[0]:
                    if sg[a]==1: n[i,a]=-n[i,a].abs().clamp(min=.97)
        return n
def can(b,m): return bool(flips_on(b,m))
