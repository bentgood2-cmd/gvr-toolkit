# API reference

Module-level functions only; private helpers are omitted. Shapes: N problems, 3 steps, d = 128, P = 23.
A **problem** is a 7-tuple `(a, o1, b, o2, c, o3, d)` with numbers in 0–22 and operators in {0: +, 1: −, 2: ×}.

## `harness/model.py`

| Name | Signature | Description |
|---|---|---|
| `GPT` | `GPT(d=128, n_layer=4, n_head=4, max_len=16)` | The latent reasoner. `hidden(emb)` returns post-final-LayerNorm hidden states; `logits(h)` applies the tied unembedding. |
| `run_latent` | `run_latent(model, prefix, n_latent=3, override=None) -> (lats, ans_logits)` | Runs the continuous thoughts. `prefix` is `(B, 8)` token ids; `override={k: (B, d)}` replaces latent k and recomputes later latents. Returns a list of `(B, d)` latents and `(B, P)` answer logits. |
| `chain` | `chain(prob) -> [v1, v2, v3]` | M1/M2 gold intermediates. Scorers only. |
| `consequence` | `consequence(prob, k, v) -> int` | The given chain readout (A0–A1): the answer implied if step k (0-based) held v. |
| `prefix_tokens`, `sample_problem`, `apply` | | Tokenisation, seeded sampling, the three operators mod 23. |

## `harness/translator.py`

| Name | Signature | Description |
|---|---|---|
| `encode` | `encode(model, probs) -> (pre, lat, y0)` | Token prefixes `(N, 8)`, latents `(N, 3, d)`, the model's answers `(N,)`. |
| `lens` | `lens(model, lat) -> (N, 3, P)` | Logit lens over value tokens. |
| `answers_with` | `answers_with(model, pre, idx, ks, vecs) -> (R,)` | Batched interventions: the answer of problem `idx[r]` when its latent `ks[r]` is replaced by `vecs[r]`. |
| `build_prototypes` | `build_prototypes(lat, gloss_vals, mask=None) -> (proto, have)` | Mean latent per (step, value); `proto (3, P, d)`, `have (3, P)`. |
| `Verifier` | `Verifier(model, proto, have)` | `check_batch(probs, pre, y0, items, use)` takes `items = [(i, k, v)]` and returns one dict per item with the result of each test in `use` (`'sub'`, `'pred'`, `'int'`) and `ok`. Malformed items return `{'ok': False, 'malformed': True}`. |
| `fit_named_clusters` | `fit_named_clusters(model, probs, pre, lat)` | Generator C: k-means per step, centroids named by intervention. |
| `translate` | `translate(model, probs, dev_state=None, stages=('G','R1','C','R3','R2'), use=('sub','pred','int'))` | Full GVR translation. With `dev_state=None` it fits prototypes, clusters and probes on `probs` (dev); otherwise it loads them. Returns `accepted (N, 3)` (−1 = abstain), `src` (stage per gloss), `lens_top1`, `state`, the final verifier `ver`, and `verifier_calls`. |
| `consequence` | module global | The readout used by every test. Scorers replace it with a discovered readout before calling `translate`. |

## `harness/verify_trans.py`

| Name | Description |
|---|---|
| `CTX` | Set `lat` (latents of the split being translated), `host_probs`, `host_pre` (the dev host pool) and `same_split` before translating. |
| `VerifierT` | Subclass of `Verifier`. With `'trans'` in `use`: V_sub + V_trans, plus V_int only when informative. Without it: identical to `Verifier`. Assign `translator.Verifier = VerifierT` to use it inside `translate`. |
| `choose_hosts(i, k, v, have_k) -> (hosts, separated)` | Seeded greedy host selection (≤ 6 hosts, ≤ 80 scanned). |

## `harness/discover.py`

| Name | Description |
|---|---|
| `gen_trees(leaves, slots)` | All binary trees using each leaf once and distinct operator slots. Trees are nested tuples `('op', slot, left, right)`; leaves are ints; `'z'` is the readout placeholder. |
| `ev(t, X, z=None)` | Vectorised evaluation over problems `X (N, 7)`. |
| `show(t)` | Readable form, e.g. `((a o1 b) o2 c)`. |
| `all_hypotheses(X)`, `readouts(E)` | The hypothesis space and the readouts compatible with E. |
| `discover(model, probs, pre, lat, y0, log=print)` | Amendment-2 discovery. Returns one entry per step with `chosen` (`E`, `F`, `nmi`, `intervention`) or `None` (unexplained), plus all scored candidates. |
| `make_consequence(vocab)` | Readout function for `translator.consequence`. |

## `harness/grow.py`, `grow2.py`, `grow3.py`

| Name | Description |
|---|---|
| `grow.Vocab` | Learned-table primitives over input positions; `augment(X)` appends their columns, `activate()` points `discover.ev` at them. |
| `grow.ev_masked(t, XA)` | Like `ev`, but problems with an unknown table cell get −1 instead of a wrapped value. |
| `grow.grow(model, probs, pre, lat, y0, log)` | Amendment 3: grammar discovery, then readout-first naming, dependency search and table primitives, repeated until no progress. Returns `(chosen, vocab, report)`. |
| `grow2.Vocab2` | Adds symbolic primitives and composed numeric primitives `G(symbol, x_S')`. |
| `grow2.interchange_symbols(model, X, pre, lat, k, j, jnames, log)` | Reads step k through step j; returns symbols per problem, the readout table `G`, `S'` and the symbol count. |
| `grow2.grow2(...)` | Amendment 4: `grow`, then interchange readouts through numerically named steps. |
| `grow3.readout(specs, voc, k, prob, z)` | Recursive readout through a chain of learned tables ending in a grammar readout. |
| `grow3.grow3(...)` | Amendment 6: `grow2`, then backward interchange through numerically or symbolically named steps and forward description. Returns `(chosen, vocab, report, specs)`. |
| `make_consequence(...)` | In each module: the readout function to assign to `translator.consequence`. |

## Scorers

`harness/score.py` … `harness/score6.py`, one per round. Usage is in USER_GUIDE.md. Each reads gold values, builds
faults, runs the translator, and writes a JSON file of `{k, n, p, ci95}` records.
