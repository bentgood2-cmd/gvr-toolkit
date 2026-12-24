"""Regression test for Amendment 27 (red on the A5 verifier, green on the uniqueness verifier).
Case: M8, heldout8 item 660 (problem (20, 0, 2, 1, 19, 2, 0), true latent 1 = 22). The last step multiplies by 0, so only transplant
decides latent 1; the A5 verifier accepts both 21 and 22 there. Property: the wrong gloss 21 is rejected, and no gloss is accepted
for that latent unless it is the only value that passes. Control (M7, whose first-stage prototypes are valid): on ten ordinary items, every gloss the A5 verifier accepts at the
true value is still accepted (uniqueness does not cost them)."""
import torch, json, sys, pickle
ND = '/home/claude/gvr-toolkit/neuralese-translator'
sys.path.insert(0, f'{ND}/harness')
import model as M, translator as T, grow3 as G3, verify_trans as VT, verify_unique as VU
T.Verifier = VT.VerifierT                                           # as score6 line 14
torch.set_num_threads(2); torch.manual_seed(0)
model = M.GPT(); model.load_state_dict(torch.load(f'{ND}/results/model_sigobf.pt')); model.eval()
H8 = json.load(open(f'{ND}/data/heldout8.json'))
probs = [tuple(p) for p in H8[:661]]          # item 660 keeps its index: transplant hosts are seeded by the item index
gold = torch.tensor([M.chain(p) for p in probs])
st = pickle.load(open(f'{ND}/results/a6_dev_state_m8.pkl', 'rb'))
pre, lat, y0 = T.encode(model, probs)
dev_probs = [tuple(p) for p in json.load(open(f'{ND}/data/dev.json'))]; dev_pre, _, _ = T.encode(model, dev_probs)
VT.CTX.update(lat=lat, host_probs=dev_probs, host_pre=dev_pre, same_split=False)           # as score6 line 49
st['voc'].activate(); T.consequence = G3.make_consequence(st['chosen'], st['voc'], st['specs'])  # as score6 line 86
d = st['translator']['new']; ver = VT.VerifierT(model, d['proto0'], d['have0'])        # the verifier translate() builds first
USE = ('sub', 'int', 'trans')
def property_holds(V):
    r21, r22 = V.check_batch(probs, pre, y0, [(660, 0, 21), (660, 0, 22)], USE)
    return (not r21['ok']) and not (r21['ok'] and r22['ok'])
old = ver; new = VU.VerifierU(model, ver.proto, ver.have)
assert gold[660, 0] == 22 and probs[660] == (20, 0, 2, 1, 19, 2, 0)
red, green = property_holds(old), property_holds(new)
# control on M7 (its first-stage prototypes come from a readable lens, so ordinary true glosses pass there)
model7 = M.GPT(); model7.load_state_dict(torch.load(f'{ND}/results/model_sig.pt')); model7.eval()
st7 = pickle.load(open(f'{ND}/results/a6_dev_state_m7.pkl', 'rb'))
pre7, lat7, y07 = T.encode(model7, probs); dev_pre7, _, _ = T.encode(model7, dev_probs)
VT.CTX.update(lat=lat7, host_probs=dev_probs, host_pre=dev_pre7, same_split=False)
st7['voc'].activate(); T.consequence = G3.make_consequence(st7['chosen'], st7['voc'], st7['specs'])
d7 = st7['translator']['new']; old7 = VT.VerifierT(model7, d7['proto0'], d7['have0']); new7 = VU.VerifierU(model7, d7['proto0'], d7['have0'])
items = [(j, k, int(gold[j, k])) for j in range(10) for k in range(3) if y07[j] == gold[j, 2]]
ro = [r['ok'] for r in old7.check_batch(probs, pre7, y07, items, USE)]; rn = [r['ok'] for r in new7.check_batch(probs, pre7, y07, items, USE)]
control = sum(ro) >= 20 and all(n for o, n in zip(ro, rn) if o)
print(f'A5 verifier: property {"holds" if red else "FAILS (red, as expected)"}; uniqueness verifier: property {"holds (green)" if green else "FAILS"}; '
      f'control (M7) {sum(ro)} of {len(ro)} accepted by A5, {sum(n for o, n in zip(ro, rn) if o)} still accepted')
assert not red and green and control, 'regression test failed'
print('PASS')
