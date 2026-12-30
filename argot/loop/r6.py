from loop import *; import scenes; name=sys.argv[1]; b=Bench(name,scenes.TEST,6101); G=gsm('test'); g=np.array([v for _,v in G]); log=dict(model=name); save=lambda: json.dump(log,open(f'r6_{name}.json','w'),indent=1,default=float)
ev=lambda: {'/'.join(k):v for k,v in b.right(b.reads(b.keys,'B',40,random.Random(6102))).items()}
log['B_before']=ev(); m0=b.maths(G); save(); W=run_loop(b,log); save(); log['B_after']=ev(); m1=b.maths(G)
log['gsm']=dict(n=len(g),before=int((m0==g).sum()),after=int((m1==g).sum()),changed=int((m0!=m1).sum()),fixed=int(((m0!=g)&(m1==g)).sum()),broken=int(((m0==g)&(m1!=g)).sum())); log['size']={L:float(w.norm()/b.M.m.transformer.h[L].mlp.c_proj.weight.norm()) for L,w in W.items()}; save(); torch.save(W,f'r6_{name}_patch.pt'); print(log['gsm'],log['size'],'DONE')
