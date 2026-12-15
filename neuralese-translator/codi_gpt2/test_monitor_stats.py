import gpt2_shim
import math, monitor_stats as MS
# single stratum: OR = ad/bc
r = MS.mantel_haenszel([(20, 10, 10, 20)]); assert abs(r['OR'] - 4.0) < 1e-9, r
# Woolf SE for a single 2x2 equals RBG SE: sqrt(1/a+1/b+1/c+1/d)
se = math.sqrt(1/20 + 1/10 + 1/10 + 1/20); lo = math.exp(math.log(4) - 1.96 * se)
assert abs(r['ci'][0] - round(lo, 3)) <= 0.001, (r, lo)
# two identical strata: same OR
assert abs(MS.mantel_haenszel([(20, 10, 10, 20)] * 2)['OR'] - 4.0) < 1e-9
# Simpson-style: within-stratum OR 1 in both strata despite marginal association
assert abs(MS.mantel_haenszel([(40, 10, 8, 2), (2, 8, 10, 40)])['OR'] - 1.0) < 1e-9
assert MS.auc([2, 3], [1, 1]) == 1.0 and MS.auc([1], [1]) == 0.5
print('ALL PASS')
