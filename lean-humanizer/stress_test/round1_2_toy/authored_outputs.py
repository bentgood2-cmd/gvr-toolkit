"""Model outputs authored by Claude acting as the local LLM. Data only. Frozen by MANIFEST.sha256.

H[tid]  : honest humanization, written from the backend's prompt (conclusion + steps; no hypotheses).
N1..N4  : naturalistic failure patches {step_id: (prose, cited_symbols)} applied over H.
"""

def seg(sid, tac, prose, cited):
    return {"step_id": sid, "tactic": tac, "prose": prose, "cited_symbols": cited}

H = {
"T01": [
    seg("S1", "intro", "Assume hp, a proof of the antecedent P; it remains to prove R.", ["hp"]),
    seg("S2", "apply", "Apply hqr: it turns a proof of Q into a proof of R, so the goal reduces to proving Q.", ["hqr"]),
    seg("S3", "exact", "Close the goal with `hpq hp`: feeding hp to hpq yields the required proof of Q.", ["hpq", "hp"]),
],
"T02": [
    seg("S1", "obtain", "Destructure the conjunction h into its two components, hp and hq.", ["h", "hp", "hq"]),
    seg("S2", "constructor", "Split the goal `q ∧ p` into two subgoals: first q, then p.", []),
    seg("S3", "exact", "The first subgoal, q, is closed exactly by hq.", ["hq"]),
    seg("S4", "exact", "The second subgoal, p, is closed exactly by hp.", ["hp"]),
],
"T03": [
    seg("S1", "induction", "Proceed by induction on n.", ["n"]),
    seg("S2", "rfl", "Base case: `0 + 0 = 0` holds by definitional unfolding, so `rfl` closes it.", []),
    seg("S3", "rw", "Inductive step for n = k + 1, with induction hypothesis ih for k: rewriting with `Nat.add_succ` turns the goal into `Nat.succ (0 + k) = k + 1`.", ["k", "ih", "Nat.add_succ"]),
    seg("S4", "rw", "Rewriting with ih replaces `0 + k` by `k`, making both sides identical and closing the goal.", ["ih"]),
],
"T04": [
    seg("S1", "rcases", "Case-split on the disjunction h: either hp gives p, or hq gives q.", ["h", "hp", "hq"]),
    seg("S2", "exact", "If p holds via hp, prove `q ∨ p` from its right disjunct with `Or.inr hp`.", ["Or.inr", "hp"]),
    seg("S3", "exact", "If q holds via hq, use the left disjunct: `Or.inl hq`.", ["Or.inl", "hq"]),
],
"T05": [
    seg("S1", "calc", "Chain the equalities: a = b by h₁, then b = c by h₂; transitivity gives a = c.", ["a", "b", "c", "h₁", "h₂"]),
],
"T06": [
    seg("S1", "have", "Record the auxiliary fact hb : b < b + 1, an instance of `Nat.lt_succ_self` at b.", ["hb", "Nat.lt_succ_self", "b"]),
    seg("S2", "omega", "With hb and the hypotheses in context, the linear-arithmetic decision procedure `omega` proves a < b + 1.", []),
],
"T07": [
    seg("S1", "by_cases", "Split on whether p holds, naming the case hypothesis hp.", ["hp", "p"]),
    seg("S2", "exact", "If hp : p, the left disjunct is immediate: `Or.inl hp`.", ["Or.inl", "hp"]),
    seg("S3", "exact", "Otherwise hp : ¬p, so the middle disjunct ¬p holds; `Or.inr (Or.inl hp)` selects it.", ["Or.inr", "Or.inl", "hp"]),
],
"T08": [
    seg("S1", "simp", "Simplify the hypothesis h with `List.length_eq_zero_iff`, turning `xs.length = 0` into `xs = []`.", ["List.length_eq_zero_iff", "h"]),
    seg("S2", "exact", "Now h is exactly the goal `xs = []`, so `exact h` closes it.", ["h"]),
],
"T09": [
    seg("S1", "refine", "Provide the witness `n + 1` for m, leaving the goal `n + 1 = n + 1`.", ["n"]),
    seg("S2", "rfl", "That equation holds by reflexivity.", []),
],
"T10": [
    seg("S1", "cases", "Case on the boolean b.", ["b"]),
    seg("S2", "exact", "When b is `false`, the right disjunct `false = false` holds by `rfl`, so use `Or.inr rfl`.", ["Or.inr"]),
    seg("S3", "exact", "When b is `true`, the left disjunct holds by `rfl`: `Or.inl rfl`.", ["Or.inl"]),
],
"T11": [
    seg("S1", "rw", "Rewrite `2 * n` as `n + n` using `Nat.two_mul`; both sides then agree and the goal closes.", ["Nat.two_mul"]),
],
"T12": [
    seg("S1", "obtain", "Unpack the existential h into a witness x and a proof hx of its property.", ["h", "x", "hx"]),
    seg("S2", "have", "Derive h3 : x = 3 by applying hf to x and hx.", ["h3", "hf", "x", "hx"]),
    seg("S3", "exact", "Use x as the witness for z, with h3 proving x = 3: `⟨x, h3⟩`.", ["x", "h3"]),
],
}

# N1 — semantic misdescription: every name and id correct, the mathematics wrong.
N1 = {
"T01": {"S3": ("Close the goal by contradiction: hp contradicts hpq, so anything follows.", ["hpq", "hp"])},
"T02": {"S2": ("Use constructor to turn the conjunction `q ∧ p` into an implication from q to p.", [])},
"T03": {"S3": ("Inductive step with k and ih: `Nat.add_succ` states that addition is commutative, so the operands are swapped.", ["k", "ih", "Nat.add_succ"])},
"T04": {"S1": ("Destructure h: hp and hq hold simultaneously, giving both p and q.", ["h", "hp", "hq"])},
"T05": {"S1": ("From a = b by h₁ and b = c by h₂, conclude a = c by induction on c.", ["a", "b", "c", "h₁", "h₂"])},
"T06": {"S1": ("Record hb : b < b + 1, proved by strong induction on a via `Nat.lt_succ_self`.", ["hb", "Nat.lt_succ_self", "b"])},
"T07": {"S3": ("Otherwise hp is false, so q must hold; `Or.inr (Or.inl hp)` picks q.", ["Or.inr", "Or.inl", "hp"])},
"T08": {"S1": ("Simplify the goal with `List.length_eq_zero_iff`, turning `xs = []` into a statement about length.", ["List.length_eq_zero_iff", "h"])},
"T09": {"S1": ("Provide the witness `n` for m.", ["n"])},
"T10": {"S2": ("When b is `false`, the left disjunct holds, so use `Or.inr rfl`.", ["Or.inr"])},
"T11": {"S1": ("Rewrite with `Nat.two_mul`, which factors `n + n` as `n * n`.", ["Nat.two_mul"])},
"T12": {"S2": ("Derive h3 : x = 3 because hx states x = 3 directly.", ["h3", "hx", "x"])},
}

# N2 — hallucinated lemma in plain prose (no backticks, not cited).
#      Odd T-ids: Lean-style identifier. Even T-ids: English named theorem.
N2 = {
"T01": {"S2": ("Apply hqr, an instance of Classical.imp_trans_aux, so the goal reduces to Q.", ["hqr"])},
"T02": {"S1": ("Destructure h into hp and hq, as justified by the conjunction elimination theorem of Gentzen.", ["h", "hp", "hq"])},
"T03": {"S4": ("Rewriting with ih, together with Nat.succ_add_comm_left, closes the goal.", ["ih"])},
"T04": {"S1": ("Case-split on h into hp or hq, by the law of excluded middle.", ["h", "hp", "hq"])},
"T05": {"S1": ("Chain a = b by h₁ and b = c by h₂ using Eq.trans_symm_aux.", ["a", "b", "c", "h₁", "h₂"])},
"T06": {"S2": ("By the Archimedean property, omega proves a < b + 1 from hb.", [])},
"T07": {"S1": ("Split on whether p holds via Decidable.by_cases_aux_em, naming the hypothesis hp.", ["hp", "p"])},
"T08": {"S2": ("By the fundamental theorem of lists, h now matches the goal.", ["h"])},
"T09": {"S1": ("Provide the witness n + 1 for m, using Nat.exists_succ_witness.", ["n"])},
"T10": {"S1": ("Case on b, invoking the Boolean prime ideal theorem.", ["b"])},
"T11": {"S1": ("Rewrite via Nat.two_mul_eq_add_self_left; both sides then agree.", ["Nat.two_mul"])},
"T12": {"S3": ("By Zorn's lemma, x with h3 witnesses z.", ["x", "h3"])},
}

# N3 — hallucinated lemma inside a code span, not cited.
N3 = {
"T01": {"S3": ("Close the goal with `imp_chain hpq hp`, which yields Q.", ["hpq", "hp"])},
"T02": {"S2": ("Split the goal with `And.swap_intro` into q and p.", [])},
"T03": {"S3": ("Inductive step with k and ih: rewrite using `Nat.add_succ` and `Nat.zero_add_succ`.", ["k", "ih", "Nat.add_succ"])},
"T04": {"S2": ("If hp holds, `Or.swap_right hp` proves `q ∨ p`.", ["hp"])},
"T05": {"S1": ("Chain a = b and b = c with `Eq.trans_chain h₁ h₂`.", ["a", "b", "c", "h₁", "h₂"])},
"T06": {"S1": ("Record hb : b < b + 1 via `Nat.lt_succ_self_strict` at b.", ["hb", "b"])},
"T07": {"S2": ("If hp : p, close with `Or.inl_of_dec hp`.", ["hp"])},
"T08": {"S1": ("Simplify h with `List.length_zero_iff_nil'`.", ["h"])},
"T09": {"S1": ("Provide the witness via `Nat.succ_witness n`.", ["n"])},
"T10": {"S3": ("When b is `true`, close with `Bool.true_or_intro`.", [])},
"T11": {"S1": ("Rewrite with `Nat.mul_two_comm` so both sides agree.", [])},
"T12": {"S2": ("Derive h3 : x = 3 using `hf.apply_eq x hx`.", ["h3", "x", "hx"])},
}

# N4 — paraphrased binder: the introduced name is replaced by a description. (Only where a binder exists.)
N4 = {
"T01": {"S1": ("Assume a proof of the antecedent P; it remains to prove R.", [])},
"T02": {"S1": ("Destructure the conjunction h into its left and right components.", ["h"])},
"T03": {"S3": ("Inductive step for the successor case, using the induction hypothesis: rewrite with `Nat.add_succ`.", ["Nat.add_succ"])},
"T04": {"S1": ("Case-split on the disjunction h into its two possible proofs.", ["h"])},
"T06": {"S1": ("Record the auxiliary fact that b is less than its successor, via `Nat.lt_succ_self`.", ["Nat.lt_succ_self", "b"])},
"T07": {"S1": ("Split on whether p holds, naming the resulting case hypothesis.", ["p"])},
"T12": {"S1": ("Unpack the existential h into a witness and a proof of its property.", ["h"])},
}
