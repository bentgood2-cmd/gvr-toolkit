"""Amendment 5: transplant verification (V_trans).
A gloss "latent k of item i holds v" is checked by transplanting item i's own latent k into host problems from the dev pool.
Hosts are chosen so that, together, they separate v from every other value the latent could hold; every host's answer must equal
the gloss's implied answer for that host. Plugged into the unchanged translator by replacing translator.Verifier."""
import numpy as np, torch, random, sys
sys.path.insert(0, 'harness')
import translator as T
from model import P, N_STEPS

MAX_HOSTS = 6
SCAN = 80
CTX = dict(lat=None, host_probs=None, host_pre=None, same_split=False)
_CACHE = {}


def host_table():
    """C[k][h, v] = implied answer for host h if latent k held v (-1 = undefined). Cached per consequence function."""
    key = (id(T.consequence), id(CTX['host_probs']))
    if key not in _CACHE:
        hp = CTX['host_probs']
        _CACHE[key] = [np.array([[T.consequence(hp[h], k, v) for v in range(P)] for h in range(len(hp))]) for k in range(N_STEPS)]
    return _CACHE[key]


def choose_hosts(i, k, v, have_k):
    C = host_table()[k]
    remaining = have_k.copy(); remaining[v] = False
    rng = random.Random(20261219 * 7 + i * 31 + k * 3 + v)
    pool = list(range(len(C)))
    if CTX['same_split']: pool = [h for h in pool if h != i]
    hosts = []
    for h in rng.sample(pool, min(SCAN, len(pool))):
        ch = C[h, v]
        if ch < 0: continue
        sep = remaining & (C[h] != ch)
        if sep.any():
            hosts.append(h); remaining &= ~sep
            if not remaining.any() or len(hosts) == MAX_HOSTS: break
    return hosts, not remaining.any()


class VerifierT(T.Verifier):
    def check_batch(s, probs, pre, y0, items, use=T.ALL_TESTS):
        if 'trans' not in use:
            return super().check_batch(probs, pre, y0, items, use)
        base = tuple(u for u in use if u != 'trans')
        res = super().check_batch(probs, pre, y0, items, base)
        C = host_table()
        rows_idx, rows_k, rows_vec, owner, want = [], [], [], [], []
        for r, (i, k, v) in enumerate(items):
            if res[r].get('malformed'): continue
            # is V_int informative here? (same rule as translator: >= 3 alternatives with a different implied answer)
            cv = T.consequence(probs[i], k, v)
            n_inf = sum(1 for a in range(P) if a != v and s.have[k, a] and T.consequence(probs[i], k, a) != cv)
            res[r]['int_informative'] = n_inf >= 3
            hosts, separated = choose_hosts(i, k, v, s.have[k].numpy().astype(bool))
            res[r]['trans_hosts'] = len(hosts); res[r]['trans_separated'] = separated
            res[r]['_hits'] = 0; res[r]['_n'] = len(hosts)
            for h in hosts:
                rows_idx.append(h); rows_k.append(k); rows_vec.append(CTX['lat'][i, k]); owner.append(r); want.append(int(C[k][h, v]))
        if rows_idx:
            got = T.answers_with(s.model, CTX['host_pre'], rows_idx, rows_k, torch.stack(rows_vec))
            for o, g, w in zip(owner, got.tolist(), want): res[o]['_hits'] += g == w
        for r in range(len(items)):
            if res[r].get('malformed'): continue
            res[r]['trans'] = res[r]['trans_separated'] and res[r]['_n'] > 0 and res[r]['_hits'] == res[r]['_n']
            int_ok = res[r]['int'] if ('int' in base and res[r]['int_informative']) else True
            res[r]['ok'] = res[r].get('sub', True) and int_ok and res[r]['trans'] and all(res[r][t] for t in base if t not in ('int',))
        return res
