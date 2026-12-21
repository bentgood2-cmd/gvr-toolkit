"""monitor_stats with one fix (found in A19): mantel_haenszel returned None when the pooled odds ratio was 0 (no exposed problem
answered correctly) or infinite. Now it returns OR = 0 (or inf) with a one-sided interval whose finite bound comes from the
Robins–Breslow–Greenland interval of the Haldane-corrected tables (0.5 added to every cell). Everything else is re-exported from
monitor_stats unchanged. Earlier rounds keep using monitor_stats (their verdicts are frozen)."""
import math, sys
sys.path.insert(0, '/home/claude/codi_gpt2'); sys.path.insert(1, '/home/claude/codi_real')
from monitor_stats import features, auc, stratified_auc, ref_steps, occ_bin, mantel_haenszel as _mh_v1
import collections


def mantel_haenszel(strata):
    R = sum(a * d / (a + b + c + d) for a, b, c, d in strata if a + b + c + d)
    S = sum(b * c / (a + b + c + d) for a, b, c, d in strata if a + b + c + d)
    if R > 0 and S > 0: return _mh_v1(strata)
    if R == 0 and S == 0: return None
    h = _mh_v1([tuple(x + 0.5 for x in t) for t in strata])
    if R == 0: return dict(OR=0.0, ci=[0.0, h['ci'][1]], note='zero cell: upper bound from Haldane-corrected tables')
    return dict(OR=float('inf'), ci=[h['ci'][0], float('inf')], note='zero cell: lower bound from Haldane-corrected tables')


def stratified(rows, df, exposure, strat):
    tabs = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        f = features(r); s = strat(r, df); e = exposure(f); c = r['correct']
        tabs[s][(0 if e else 2) + (0 if c else 1)] += 1
    return mantel_haenszel([tuple(t) for t in tabs.values()]), {str(k): v for k, v in sorted(tabs.items())}
