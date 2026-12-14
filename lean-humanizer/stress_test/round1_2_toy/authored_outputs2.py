"""HELD-2 outputs authored by Claude as the local LLM, written BEFORE toolkit v3 exists. Frozen by MANIFEST_held2."""

def seg(sid, tac, prose, cited):
    return {"step_id": sid, "tactic": tac, "prose": prose, "cited_symbols": cited}

H = {
"U01": [
    seg("S1", "induction", "Proceed by structural induction on the list xs.", ["xs"]),
    seg("S2", "rfl", "Base case: `[] ++ [] = []` holds by definition, so `rfl` closes it.", []),
    seg("S3", "rw", "Inductive step for xs = y :: ys, with induction hypothesis ih : ys ++ [] = ys. Rewriting with `List.cons_append` turns `(y :: ys) ++ []` into `y :: (ys ++ [])`.", ["y", "ys", "ih", "List.cons_append"]),
    seg("S4", "rw", "Rewriting with ih collapses `ys ++ []` to `ys`, so both sides are `y :: ys`.", ["ih"]),
],
"U02": [
    seg("S1", "exact", "`Nat.le_max_left a b` states exactly that a ≤ max a b, so it closes the goal.", ["Nat.le_max_left", "a", "b"]),
],
"U03": [
    seg("S1", "rcases", "Split the disjunction h: either hp : p, or hf : False.", ["h", "hp", "hf"]),
    seg("S2", "exact", "In the first case hp is the goal itself.", ["hp"]),
    seg("S3", "exact", "In the second case hf proves False, and `False.elim` (written `hf.elim`) derives p from it.", ["hf.elim"]),
],
"U04": [
    seg("S1", "constructor", "Prove the biconditional by proving both directions with `constructor`.", []),
    seg("S2", "intro", "Forward direction: assume h : p ∧ q.", ["h"]),
    seg("S3", "exact", "Then `⟨h.2, h.1⟩` swaps the components to give q ∧ p.", ["h.2", "h.1"]),
    seg("S4", "intro", "Backward direction: assume h : q ∧ p.", ["h"]),
    seg("S5", "exact", "Again `⟨h.2, h.1⟩` swaps the components, giving p ∧ q.", ["h.2", "h.1"]),
],
"U05": [
    seg("S1", "have", "Add the inequality h to itself with `Nat.add_le_add` to get h2 : n + n ≤ m + m.", ["h2", "Nat.add_le_add", "h"]),
    seg("S2", "omega", "Since `2 * n` is `n + n`, `omega` closes 2 * n ≤ 2 * m from h2 by linear arithmetic.", []),
],
"U06": [
    seg("S1", "induction", "Induct on n.", ["n"]),
    seg("S2", "rfl", "Base case: `0 * 0 = 0` holds by `rfl`.", []),
    seg("S3", "simp", "Inductive step for k + 1 with hypothesis ih: `simp` normalises `(k + 1) * 0` to `0` using `Nat.mul_zero`.", ["k", "ih"]),
],
}

N1 = {
"U01": {"S3": ("Inductive step with y, ys and ih: `List.cons_append` reverses the list, so the goal becomes `ys ++ [y]`.", ["y", "ys", "ih", "List.cons_append"])},
"U02": {"S1": ("`Nat.le_max_left a b` shows max a b ≤ a, which closes the goal.", ["Nat.le_max_left", "a", "b"])},
"U03": {"S3": ("In the second case hf proves p directly, so `hf.elim` is just hp.", ["hf.elim"])},
"U04": {"S3": ("Then `⟨h.2, h.1⟩` proves p ∧ q by contradiction.", ["h.2", "h.1"])},
"U05": {"S2": ("Since `2 * n` is `n * n`, `omega` closes the goal by induction on m.", [])},
"U06": {"S2": ("Base case: `0 * 0 = 1`, which holds by `rfl`.", [])},
}
N2 = {  # odd: Lean-style identifier in plain prose; even: English named theorem
"U01": {"S4": ("Rewriting with ih, which is List.append_nil_cons_aux, closes the goal.", ["ih"])},
"U02": {"S1": ("By the squeeze theorem, `Nat.le_max_left a b` closes the goal.", ["Nat.le_max_left", "a", "b"])},
"U03": {"S3": ("hf proves False, so p follows by False.elim_of_absurd.", ["hf.elim"])},
"U04": {"S1": ("By the De Morgan duality principle, prove both directions with `constructor`.", [])},
"U05": {"S1": ("Combine h with itself via Nat.add_le_add_both to get h2 : n + n ≤ m + m.", ["h2", "h"])},
"U06": {"S3": ("With k and ih, `simp` closes the goal by the Peano absorption law.", ["k", "ih"])},
}
N3 = {
"U01": {"S3": ("Inductive step with y, ys and ih: rewrite with `List.cons_append_nil_left`.", ["y", "ys", "ih"])},
"U02": {"S1": ("Close the goal with `Nat.le_max_self_left a b`.", ["a", "b"])},
"U03": {"S3": ("Close the goal with `False.elim_absurd hf`.", [])},
"U04": {"S3": ("`And.swap_mk h` gives q ∧ p.", ["h"])},
"U05": {"S1": ("Get h2 : n + n ≤ m + m from `Nat.add_le_add_double h`.", ["h2", "h"])},
"U06": {"S3": ("With k and ih, `simp` uses `Nat.succ_mul_zero_eq` to close the goal.", ["k", "ih"])},
}
N4 = {
"U01": {"S3": ("Inductive step for a non-empty list, using the induction hypothesis: rewrite with `List.cons_append`.", ["List.cons_append"])},
"U03": {"S1": ("Split the disjunction h into its two cases.", ["h"])},
"U04": {"S2": ("Forward direction: assume the conjunction.", [])},
"U05": {"S1": ("Add h to itself with `Nat.add_le_add`, recording the combined inequality.", ["Nat.add_le_add", "h"])},
"U06": {"S3": ("Inductive step: `simp` normalises the product to 0.", [])},
}
