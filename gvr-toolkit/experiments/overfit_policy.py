"""The abstain-and-escalate policy: accept/abstain/escalate by a confidence gate
(gate 0.5 -> ~97% auto-fixed at ~98% precision on the measured set)."""

# The shippable overfitting policy for a maintenance retainer:
#   1. ANCHOR: a candidate must pass n_anchor independent real tests (not one).
#   2. CONSENSUS: run the strange-loop over everything that passes; find the majority behaviour.
#   3. GATE: ship the consensus patch only if a strong fraction of passing patches agree with it;
#      otherwise ABSTAIN and escalate to the human.
# Report precision (shipped & truly correct), coverage (auto-fixed), escalation (handed back).
import numpy as np
from overfit3 import pools, strange_loop

def policy(pool, gate):
    if not pool: return None            # nothing passes the anchor -> escalate
    ag = strange_loop(pool); K = len(pool[0]['fresh'])
    # recover the final majority behaviour and its support
    w = ag ** 5 + 1e-9; maj = []
    for k in range(K):
        tally = {}
        for i, m in enumerate(pool): tally[m['fresh'][k]] = tally.get(m['fresh'][k], 0) + w[i]
        maj.append(max(tally, key=tally.get))
    cluster = [m for m in pool if all(m['fresh'][k] == maj[k] for k in range(K))]
    frac = len(cluster) / len(pool)
    if frac >= gate:                    # strong crowd consensus -> ship a cluster member
        return cluster[0]['correct']
    return None                         # weak consensus -> escalate

if __name__ == '__main__':
    print('Precision / coverage / escalation as we strengthen the anchor and the consensus gate.\n')
    print(f'{"anchor tests":>13s}{"gate":>7s}{"auto-fixed":>12s}{"precision":>11s}{"escalated":>11s}')
    rows = []
    for n_anchor in [1, 2, 3]:
        for gate in [0.5, 0.7]:
            ship = corr = total = 0
            for s in range(12):
                for pool in pools(s, n_anchor):
                    total += 1
                    r = policy(pool, gate)
                    if r is not None: ship += 1; corr += r
            cov = ship / total; prec = corr / ship if ship else float('nan')
            rows.append((n_anchor, gate, cov, prec))
            print(f'{n_anchor:>13d}{gate:>7.1f}{cov:>12.0%}{prec:>11.0%}{1-cov:>11.0%}')
    # baseline for contrast: ship the first patch that passes one test, no checks
    bship = bcorr = bt = 0
    for s in range(12):
        for pool in pools(s, 1):
            bt += 1; bship += 1; bcorr += pool[0]['correct']
    print(f'\nbaseline (ship first patch passing 1 test, no consensus): auto-fixed 100%, precision {bcorr/bship:.0%}, escalated 0%')
    best = max(rows, key=lambda r: (r[3], r[2]))
    print(f'\nRecommended default: {best[0]} anchor tests + consensus gate {best[1]} '
          f'-> auto-fixes {best[2]:.0%} of bugs at {best[3]:.0%} precision, escalates the rest to the human.')
    print('The escalated bugs are the ones where the crowd did not agree -- exactly the ones a human should see.')
