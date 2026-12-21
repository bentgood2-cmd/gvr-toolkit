"""Point the frozen audit code's data loader at SVAMP (audit.load_data is looked up at call time). Import after a model shim."""
import sys
sys.path.insert(0, '/home/claude/svamp_round')
import audit as A, svamp_data as SD
_DF = SD.frame()
A.load_data = lambda: (_DF, {})
