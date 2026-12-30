import numpy as np, math
comp = lambda f, g: np.where(f >= 0, g[f], -1)
def algebra(D0, rounds=8, pmin=.5, nmin=12, own=4., share=.5, say=print):
    """Self-repair. Any two-instruction route j then k that has behaved like instruction i is a witness for every cell of i, weighted by the log-odds of
    its record. The original measurement stays a witness in every round, so repairs cannot drift away from the data. No majority: the cell is blank."""
    D = D0.copy(); N, K = D.shape; prev = None
    for q in range(rounds):
        V = np.zeros((N, K, N)); z0, i0 = np.where(D0 >= 0); V[z0, i0, D0[z0, i0]] += own
        for j in range(K):
            for k in range(K):
                h = comp(D[:, j], D[:, k]); z = np.where(h >= 0)[0]
                if len(z) < nmin: continue
                o = (h >= 0)[:, None] & (D >= 0); n = o.sum(0); g = ((h[:, None] == D) & o).sum(0); p = (g + .5) / (n + 1)
                for i in np.where((n >= nmin) & (p > pmin))[0]:
                    if i not in (j, k): V[z, i, h[z]] += math.log(p[i] / (1 - p[i]))
        tot, top = V.sum(-1), V.max(-1); new = np.where((tot > 0) & (top >= share * tot), V.argmax(-1), -1)
        ch = int((new != D).sum()); say('algebra', q, 'changed', ch); D = new
        if ch == 0 or (prev is not None and ch >= prev and q > 3): break
        prev = ch
    return D
