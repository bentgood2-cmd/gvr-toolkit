import pickle; from score import *
def inr(X,D):
    o=X.out; T=np.array([[TF(t,x,int(o[z])) for t,x in INSTR] for z in range(X.N)]); m=np.isin(T,range(1,61))&np.isin(o,range(1,61))[:,None]; return round(float((np.where(D>=0,o[D],-9)==T)[m].mean()),4)
for f in ('dc1','dk1'):
    X=pickle.load(open(f+'.pkl','rb')); r=random.Random(33); P=probs(r,1500); g=np.array([gold(*p) for p in P])
    for need,ag in ((0,.95),(0,.8),(.2,.8),(.4,.8),(.4,.95),(.55,.8),(.4,.65)):
        D=refine(X,need,say=lambda*a:0); E=entry(X,D); q=predict(X,D,E,P); C=Compiler(D,2,2,ag); rr=random.Random(3); ok=np_=0
        for _ in range(100):
            s=v=rr.randint(1,60); ops=[]
            while len(ops)<32:
                i=rr.choice([k for k in range(ADD) if INSTR[k][1]<=9]); u=TF(*INSTR[i],v)
                if 0<u<=60: v=u; ops.append(i)
            z,rest=E.get(s,0),ops
            while rest and z>=0:
                k,rest=C.fold(rest,z); np_+=1
                for i in k: z=D[z,i] if z>=0 else -1
            ok+= z>=0 and X.out[z]==v
        print(f,need,ag,'dropped',X.dropped,cells(X,D),'in-range',inr(X,D),'right',(q==g).mean().round(3),'| 32-step on table: right',ok/100,'problems',np_/100,flush=True)
