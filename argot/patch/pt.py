import sys; sys.path.insert(0,'../multi'); from lm import *; import random
S='A bus leaves the station with {a} passengers.'; Q=' How many passengers are on the bus now?'
def pairs(r,n):
    o=[]
    while len(o)<n:
        a,x=r.randint(12,40),r.randint(2,19)
        if a-x>0 and x!=a: o.append((a,x))
    return o
TAIL=' {y} passengers get off.'
def mk(sent,p,start=S,ask=Q,tail=TAIL,y=3): return [start.format(a=a)+sent.format(x=x)+tail.format(y=y)+ask for a,x in p]
def reads(M,sent,p,**k):
    s=M.show(M.go(mk(sent,p,**k),stop=0)[0][:,0]); A=np.array(p); return float((s==A[:,0]+A[:,1]).mean()),float((s==A[:,0]-A[:,1]).mean())
