"""Post-hoc (labelled as such in the paper): correlation of misses between checks.
The pre-registered H4 statistic, joint/product, cannot exceed 1/max(miss rate), so it
cannot reach 1.5 when miss rates are high. Here: the phi coefficient of the two miss
indicators over errors, and overlap = joint / min(miss_a, miss_b) (1 = one check's
misses are a subset of the other's)."""
import itertools, json, math
d = json.load(open("study2_results.json"))
KEYS = {"S1": ["units", "examples", "typical", "full"], "S2": ["examples", "typical", "full", "sym_pos", "sym_real"],
        "S3": ["units", "examples", "ideal_sim", "rich_data"]}
out = {}
for cls, keys in KEYS.items():
    errs = [q for q in d[cls] if q["error"]]
    for a, b in itertools.combinations(keys, 2):
        A = [bool(q[a]) for q in errs]; B = [bool(q[b]) for q in errs]; n = len(errs)
        n11 = sum(x and y for x, y in zip(A, B)); n10 = sum(x and not y for x, y in zip(A, B))
        n01 = sum(y and not x for x, y in zip(A, B)); n00 = n - n11 - n10 - n01
        den = math.sqrt((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00))
        phi = (n11 * n00 - n10 * n01) / den if den else None
        ma, mb = (n11 + n10) / n, (n11 + n01) / n
        out[f"{cls} {a}~{b}"] = dict(miss_a=round(ma, 3), miss_b=round(mb, 3), joint=round(n11 / n, 3),
                                     ratio=round(n11 / n / (ma * mb), 2) if ma * mb else None,
                                     ratio_ceiling=round(1 / max(ma, mb), 2) if max(ma, mb) else None,
                                     phi=round(phi, 2) if phi is not None else None,
                                     overlap=round(n11 / n / min(ma, mb), 2) if min(ma, mb) else None)
for k, v in out.items():
    print(f"{k:28s} {v}")
json.dump(out, open("correlation_results.json", "w"), indent=1)
