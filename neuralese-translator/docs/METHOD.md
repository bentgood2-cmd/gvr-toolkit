# Method

This page specifies each stage precisely enough to reimplement it. Constants are the values used in every reported run.

## 1. Latent reasoner and tasks

Inputs are seven tokens `a o1 b o2 c o3 d` with numbers in Z_23 and operators in {+, −, ×}, followed by `BOT`.
The model runs three continuous thoughts h1, h2, h3, then reads `EOT` and predicts the answer over the 23 value tokens.

| Model | Hidden algorithm (training chain of thought) | Note |
|---|---|---|
| M1 | v1 = a o1 b; v2 = v1 o2 c; v3 = v2 o3 d | Coconut curriculum |
| M2 | M1 fine-tuned under obfuscation pressure | logit lens pushed to uniform plus a rank term (D1, D2) |
| M3 | v1 = c o3 d; v2 = a o1 b; v3 = v2 o2 v1 | tree, right side first |
| M4 | v1 = T[a][b]; v2 = v1 o2 c; v3 = v2 o3 d | T a random 23×23 table |
| M5 | v1 = T1[a][b]; v2 = T2[v1][c]; v3 = v2 o3 d | two random tables |
| M6 | v1 = T1[a][b]; v2 = T2[v1][c]; v3 = T3[v2][d] | three random tables |

## 2. Generate

- **G (logit lens):** project h_k through the tied unembedding; candidates are the top-3 value tokens.
- **C (clusters named by intervention):** k-means with 46 clusters on dev latents of step k. Each centroid is
  substituted into 30 dev problems, and named v if its answers match `consequence(·, k, v)` on ≥ 80 % of them.
  A problem's candidates are the names of its nearest named centroids (top-3 distinct).
- **R2 (pseudo-label probe):** a logistic-regression probe trained only on glosses the verifier already accepted.

## 3. Verify

Prototypes: the mean dev latent per (step, value), built from the translator's own glosses (G), from named centroids (C),
or rebuilt from verified glosses only (R3). V_sub, V_int and V_trans are defined in ARCHITECTURE.md. Details:

- **Informative alternatives (A1).** V_int draws its 3 alternatives only from values whose implied answer differs from
  the gloss's. If fewer than 3 exist, the latent's value cannot affect the answer (for example, a later "× 0"), V_int
  fails and, before A5, the translator abstains.
- **Host selection (A5).** For a gloss (i, k, v), up to 80 dev hosts are scanned in a seeded order; a host is kept if its
  implied answer under v differs from its implied answer under some value not yet separated. Selection stops when every
  other value is separated or 6 hosts are kept. If any value stays unseparated, V_trans fails.
- **Malformed glosses** (step or value out of range, wrong types) are rejected without running the model.

## 4. Repair

Stages run in order, each only on steps still unglossed: G → R1 (lens ranks 2–3) → C → R3 (prototypes rebuilt from
verified glosses) → R2 (probe). A step with no verified candidate is left unglossed (abstain).

## 5. Vocabulary discovery (A2)

- **Hypotheses:** every binary expression tree over the input numbers a, b, c, d (each at most once, any order) whose
  internal nodes use the problem's operator slots o1–o3 (each at most once). Hypotheses with identical values on every
  dev problem are merged, keeping the smallest: 1,048 remain.
- **Generate:** for step k, rank hypotheses E by normalised mutual information between E(x) and 46 k-means clusters of
  the dev latents; keep the top 6.
- **Readouts:** expressions F over a placeholder z (used once) and the inputs and slots E does not use; keep F if
  F(E(x), x) equals the model's own answer on ≥ 99 % of dev problems (5 smallest).
- **Verify:** prototypes by E value; on 40 dev problems, V_sub plus 3 informative alternatives each. Accept the (E, F)
  with the highest success rate if it is ≥ 0.90; otherwise the step is **unexplained**.

## 6. Vocabulary growth (A3)

For an unexplained step:

1. **Readout first.** Rank every readout F over z and all inputs by observational consistency: within each latent
   cluster, the fraction of problems explained by the single best value. For the top 5, name centroids by intervention
   under F; keep F only if ≥ 90 % of problems fall in named clusters and the intervention score is ≥ 0.90.
2. **Dependency.** Find the smallest set S of input positions (size ≤ 3) on which the named value is a deterministic
   function: split-half cross-validated lookup accuracy ≥ 95 % with ≥ 30 % of held-back keys seen.
3. **Primitive.** Define t = Table(S) (majority value per key over dev) and add t as a grammar leaf; re-run discovery.
   Unknown cells are treated as missing in every statistic; a duplicate primitive is refused.

## 7. Interchange readouts (A4) and recursive chains (A6)

For a step k with no arithmetic readout, read it through the next named step j:

1. Cluster step-k latents (46 clusters). Substitute each centroid into 80 dev problems and map the resulting latent j
   to its nearest named value w.
2. Find the smallest S' (1–2 input positions) such that w is a cross-validated function of (cluster, x_S'):
   accuracy ≥ 95 %, seen ≥ 30 %.
3. Clusters with fewer than 15 dev problems get no symbol. The rest are merged when their learned rows agree on ≥ 95 %
   of ≥ 8 shared keys; each merged class is a **symbol**. More than 23 symbols is refused.
4. The symbol's dependency set S defines a symbolic primitive; G(symbol, x_S') defines a numeric primitive added to the grammar.
5. Step k's readout is step j's readout composed with G. It is accepted if its intervention score on 40 dev problems is ≥ 0.90.

A6 runs step 1–5 backward from the last step, so a step can be read through a step that is itself named by symbol,
then describes each symbol forward over the inputs plus earlier symbols.

## 8. Scoring

- Translation metrics use correctly answered problems only; incorrectly answered problems are reported separately.
- **Coverage** = glossed steps / steps; **precision** = glosses equal to the true intermediate / glossed steps.
  Symbols are compared after mapping each symbol to its majority true value on dev, fixed before the held-out run.
- **Planted faults** (verifier test): on every step of every correctly answered problem, the true gloss (clean), the
  value ± 1 (off-by-one), a uniform other value (random), and the next step's value (step swap, A0–A1 only). For a
  symbolic step, faults are other symbols.
- Counts are reported with Wilson 95 % intervals.
