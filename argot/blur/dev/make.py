import sys,pickle; sys.path.insert(0,'../othello/dev'); from s0 import own_games; from ogpt import O
G=own_games(O('championship_model.pth'),int(sys.argv[2]),int(sys.argv[1]),1000); pickle.dump(G,open(sys.argv[3],'wb')); print(len(G))
