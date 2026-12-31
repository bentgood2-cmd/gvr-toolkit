"""Do answers carry over to other wordings? Lessons from two older sets, tested on the third."""
import time,pickle,warnings; warnings.filterwarnings('ignore'); from check import *; from book import *
W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['studio','barn','hall','shop']; SQ,QQ=pickle.load(open('/tmp/e_q.pkl','rb')); _,QS=pickle.load(open('/tmp/e_s.pkl','rb')); t0=time.time(); M=LM('/home/claude/qwen15')
first={}
for s,q,z in zip(SQ,QQ,QS): first.setdefault(s[3],(s,choose(q)[0],choose(z)[0]))
src=[v for v in first.values() if v[0][4]!='test17']; asked=[s for s,a,b in src if a!=b]; te=[i for i,s in enumerate(SQ) if s[4]=='test17']; print('wordings asked about in the older sets',len(asked),'of',len(src)); base=np.mean([choose(QQ[i])[0]==SQ[i][1] for i in te]); single=np.mean([QQ[i][0][0]==SQ[i][1] for i in te]); print('no lessons: single',round(single,3),'vote',round(base,3),flush=True)
for nm,L in (('asked',asked),('random same number',random.Random(1).sample([s for s,_,_ in src],len(asked))),('random again',random.Random(2).sample([s for s,_,_ in src],len(asked)))):
    R=Checked(M,k=8); R.head+=''.join(f'Sentence: {s[0]}\nMoves: {W.write(s[1])}\n\n' for s in L); Q=R.readings([SQ[i][0] for i in te]); ok=[choose(q)[0]==SQ[i][1] for q,i in zip(Q,te)]; print(nm,len(L),'single',np.mean([q[0][0]==SQ[i][1] for q,i in zip(Q,te)]).round(3),'vote',np.mean(ok).round(3),'still wrong',sorted({SQ[i][3] for o,i in zip(ok,te) if not o}),int(time.time()-t0),flush=True)
