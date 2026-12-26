"""Amendment 27: the uniqueness rule. A gloss "latent k of item i holds v" is accepted only if it passes the A5 transplant verifier
(verify_trans.VerifierT) AND no other value passes it on the same item and latent. Diagnosed on M8, heldout8 item 660 latent 1:
the final step multiplies by 0, so only transplant can decide; one host made the thought act as 21 and another as 22, and both
values passed. A translation must be unique, so such items now abstain."""
import sys
sys.path.insert(0, '/home/claude/gvr-toolkit/neuralese-translator/harness')
import verify_trans as VT
from model import P


class VerifierU(VT.VerifierT):
    def check_batch(s, probs, pre, y0, items, use=('sub', 'int', 'trans')):
        res = super().check_batch(probs, pre, y0, items, use)
        if 'trans' not in use:
            return res
        rivals, owner = [], []
        for r, (i, k, v) in enumerate(items):
            if res[r].get('ok'):
                for a in range(P):
                    if a != v: rivals.append((i, k, a)); owner.append(r)
        if rivals:
            rr = super().check_batch(probs, pre, y0, rivals, use)
            for o, x, (i, k, a) in zip(owner, rr, rivals):
                if x.get('ok'):
                    res[o].setdefault('rivals', []).append(a); res[o]['ok'] = False
        return res
