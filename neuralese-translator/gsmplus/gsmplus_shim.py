"""Point the frozen audit code's data loader at GSM-Plus distraction insertion (import after a model shim)."""
import sys
sys.path.insert(0, '/home/claude/a20')
import audit as A, gsmplus_data as GD
_DF = GD.frame()
A.load_data = lambda: (_DF, {})
