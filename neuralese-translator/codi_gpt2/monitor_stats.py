"""Monitor statistics for Amendment 15 (also used on dev). Features from audit14-format rows; difficulty strata; Mantel-Haenszel."""
import math, collections
import audit as A


def features(r):
    vals = r['values']
    u = len({(v['value'], tuple(c['own_carriers'])) for v in vals for c in v['candidates'] if c['tierR'] and c.get('tierC')})
    ref = sum(1 for v in vals if v['candidates'] and not any(c['tierR'] for c in v['candidates']))
    return dict(u=u, ref=ref, v2=u - ref, occ=r['n_occ'])


def auc(pos, neg):
    if not pos or not neg: return None
    return sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg))


def mantel_haenszel(strata):
    """strata: list of 2x2 tables (a=exposed&correct, b=exposed&wrong, c=unexposed&correct, d=unexposed&wrong).
    Returns pooled OR and Robins-Breslow-Greenland 95% CI."""
    R = S = PR = PSQS = QS = 0.0
    for a, b, c, d in strata:
        n = a + b + c + d
        if n == 0: continue
        r_, s_ = a * d / n, b * c / n
        P, Q = (a + d) / n, (b + c) / n
        R += r_; S += s_; PR += P * r_; PSQS += P * s_ + Q * r_; QS += Q * s_
    if R == 0 or S == 0: return None
    OR = R / S
    var = PR / (2 * R * R) + PSQS / (2 * R * S) + QS / (2 * S * S)
    se = math.sqrt(var)
    return dict(OR=round(OR, 3), ci=[round(math.exp(math.log(OR) - 1.96 * se), 3), round(math.exp(math.log(OR) + 1.96 * se), 3)])


def stratified(rows, df, exposure, strat):
    tabs = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        f = features(r); s = strat(r, df); e = exposure(f); c = r['correct']
        tabs[s][(0 if e else 2) + (0 if c else 1)] += 1
    return mantel_haenszel([tuple(t) for t in tabs.values()]), {str(k): v for k, v in sorted(tabs.items())}


def ref_steps(r, df):
    st = A.parse_program(df.answer[r['problem']]); return min(len(st), 5) if st else 5


def occ_bin(r, df):
    return min(r['n_occ'], 6)


def stratified_auc(rows, df, strat, key='v2'):
    """Weighted mean of within-stratum AUROCs (weights = pos*neg pairs)."""
    g = collections.defaultdict(lambda: ([], []))
    for r in rows: g[strat(r, df)][0 if r['correct'] else 1].append(features(r)[key])
    num = den = 0.0
    for pos, neg in g.values():
        a = auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4) if den else None
