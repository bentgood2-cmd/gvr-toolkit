import sys; sys.path.insert(0, '/home/claude/a20'); sys.path.insert(1, '/home/claude/codi_gpt2'); sys.path.insert(2, '/home/claude/codi_real')
import monitor_stats as V1, monitor_stats_v2 as V2
a19 = [(0, 8, 141, 66), (0, 1, 43, 21)]                       # A19's tables (mismatch present, by reference steps)
assert V1.mantel_haenszel(a19) is None                         # the defect: undefined for an odds ratio of 0
r = V2.mantel_haenszel(a19); assert r['OR'] == 0.0 and r['ci'][0] == 0.0 and 0 < r['ci'][1] < 1, r
assert V2.mantel_haenszel([(20, 10, 10, 20)]) == V1.mantel_haenszel([(20, 10, 10, 20)])   # unchanged when finite
inf = V2.mantel_haenszel([(5, 0, 10, 20)]); assert inf['OR'] == float('inf') and inf['ci'][0] > 1, inf
assert V2.mantel_haenszel([(0, 0, 10, 20)]) is None
print('ALL PASS', r)
