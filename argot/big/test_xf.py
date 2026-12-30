from sim import *
def test_shorten_keeps_meaning_and_plans_reach_goals():
    w=Big(0); A=Sim(w); X=Learner(A,1,say=lambda*a:0).learn(); words(X,A); g=np.random.default_rng(3); P=Planner(X)
    for _ in range(40):
        S=w.starts(1,g); O=[int(x) for x in g.integers(0,w.NI,40)]; q=shorten(X,O,range(6)); a=A.go(S,np.array([O])); b=A.go(S,np.array([q])) if q else S; assert (a[0,:6]==b[0,:6]).all() and len(q)<=40
        G=w.starts(1,g)[0]; Z=L0=X.L.see(S)[0]; goal={f:X.L.val[f][int(w.tok[f,G[f]])] for f in range(6)}; pl=P.plan(Z,goal); assert pl is not None; e=A.go(S,np.array([pl])) if pl else S; assert (e[0,:6]==G[:6]).all()
