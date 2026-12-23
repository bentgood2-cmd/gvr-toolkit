"""Geometric readability of a toy model's latents (no translator): logit-lens top-1, linear-probe accuracy (multinomial logistic
regression, fit on one problem set, scored on another), nearest-class-mean accuracy, and isotropy (Epps–Pulley vs N(0,I)).
usage: readability.py MODEL FIT_SPLIT EVAL_SPLIT"""
import sys, json, torch, numpy as np
sys.path.insert(0, '/home/claude/gvr-toolkit/neuralese-translator/harness'); sys.path.insert(1, '/home/claude/a26')
import model as M, sigreg as SG
from sklearn.linear_model import LogisticRegression
ND = '/home/claude/gvr-toolkit/neuralese-translator'
torch.set_num_threads(2)
def latents(model, split):
    probs = [tuple(p) for p in json.load(open(f'{ND}/data/{split}.json')) if True]
    with torch.no_grad():
        lats, ans = M.run_latent(model, torch.tensor([M.prefix_tokens(p) for p in probs]))
    g = np.array([M.chain(p) for p in probs])
    return [h.numpy() for h in lats], ans.argmax(-1).numpy(), g, lats
def report(path, fit, ev):
    model = M.GPT(); model.load_state_dict(torch.load(path)); model.eval()
    Lf, _, gf, _ = latents(model, fit); Le, ye, ge, lt = latents(model, ev)
    out = dict(model=path, acc=float((ye == ge[:, 2]).mean()))
    with torch.no_grad():
        out['lens_top1'] = [float((model.logits(lt[k])[:, :M.P].argmax(-1).numpy() == ge[:, k]).mean()) for k in range(3)]
    out['probe'] = []; out['ncm'] = []; out['ep'] = []; out['ep_whitened'] = []
    g = torch.Generator().manual_seed(0)
    for k in range(3):
        clf = LogisticRegression(max_iter=3000, C=1.0).fit(Lf[k], gf[:, k]); out['probe'].append(float(clf.score(Le[k], ge[:, k])))
        mu = np.stack([Lf[k][gf[:, k] == v].mean(0) if (gf[:, k] == v).any() else np.full(Lf[k].shape[1], 1e9) for v in range(M.P)])
        out['ncm'].append(float((((Le[k][:, None] - mu[None]) ** 2).sum(-1).argmin(1) == ge[:, k]).mean()))
        X = torch.tensor(Le[k]); out['ep'].append(round(float(SG.epps_pulley(X, gen=g)), 3))
        Xs = (X - X.mean(0)) / X.std(0)                                    # standardized per dimension
        out['ep_whitened'].append(round(float(SG.epps_pulley(Xs, gen=g)), 3))
    out['ep_gaussian_reference'] = round(float(SG.epps_pulley(torch.randn(len(Le[0]), Le[0].shape[1], generator=g), gen=g)), 3)
    return out
if __name__ == '__main__':
    print(json.dumps(report(*sys.argv[1:4])))
