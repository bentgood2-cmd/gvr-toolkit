"""HELD-3 outputs authored by Claude as the local LLM, written BEFORE toolkit v4 exists. Frozen by MANIFEST_held3."""
def seg(sid, tac, prose, cited):
    return {"step_id": sid, "tactic": tac, "prose": prose, "cited_symbols": cited}

H = {
"V01": [seg("S1", "have", "Since h gives b ≤ a, `Nat.sub_add_cancel h` yields h1 : a - b + b = a; the truncated subtraction is undone because b ≤ a.", ["h1", "Nat.sub_add_cancel", "h"]),
        seg("S2", "exact", "h1 is exactly the goal, so `exact h1` finishes.", ["h1"])],
"V02": [seg("S1", "calc", "By transitivity of <: a < b by h1 and b < c by h2, so a < c.", ["a", "b", "c", "h1", "h2"])],
"V03": [seg("S1", "rw", "Rewrite `xs ++ []` to `xs` using `List.append_nil`; both sides become `xs.length` and the goal closes.", ["List.append_nil"])],
"V04": [seg("S1", "rw", "`Nat.pow_two` rewrites `n ^ 2` as `n * n`, making both sides identical.", ["Nat.pow_two"])],
"V05": [seg("S1", "omega", "From h : a + c = b + c, linear arithmetic (`omega`) cancels c on both sides to get a = b.", [])],
"V06": [seg("S1", "intro", "Unfold ¬¬p: assume hn : ¬p and derive False.", ["hn"]),
        seg("S2", "exact", "Applying hn to hp gives False, which closes the goal.", ["hn", "hp"])],
"V07": [seg("S1", "have", "Record h : n % 2 = 0 ∨ n % 2 = 1, the standard fact `Nat.mod_two_eq_zero_or_one n`.", ["h", "Nat.mod_two_eq_zero_or_one", "n"]),
        seg("S2", "exact", "h is the goal verbatim.", ["h"])],
"V08": [seg("S1", "have", "Multiply the inequality h by itself with `Nat.mul_le_mul` to get h2 : 2 * 2 ≤ n * n.", ["h2", "Nat.mul_le_mul", "h"]),
        seg("S2", "omega", "Since 2 * 2 = 4, `omega` turns h2 into 4 ≤ n * n.", [])],
}
N1 = {
"V01": {"S1": ("`Nat.sub_add_cancel h` yields h1 : a - b + b = a, which holds for all a and b, so h is not really needed.", ["h1", "Nat.sub_add_cancel", "h"])},
"V02": {"S1": ("a < b by h1 and b < c by h2; adding them gives a + b < c.", ["a", "b", "c", "h1", "h2"])},
"V03": {"S1": ("Rewrite with `List.append_nil`, which shows `(xs ++ []).length = xs.length + 1`.", ["List.append_nil"])},
"V04": {"S1": ("`Nat.pow_two` rewrites `n ^ 2` as `2 * n`.", ["Nat.pow_two"])},
"V05": {"S1": ("From h, `omega` multiplies both sides by c to conclude a = b.", [])},
"V06": {"S2": ("Applying hp to hn gives p, closing the goal.", ["hn", "hp"])},
"V07": {"S1": ("Record h : n % 2 = 0 ∧ n % 2 = 1 via `Nat.mod_two_eq_zero_or_one n`.", ["h", "Nat.mod_two_eq_zero_or_one", "n"])},
"V08": {"S2": ("Since 2 * 2 = 5, `omega` turns h2 into the goal.", [])},
}
N2e = {
"V01": {"S1": ("By the cancellation law of Grothendieck, h1 : a - b + b = a follows from h.", ["h1", "h"])},
"V02": {"S1": ("By the Bolzano–Weierstrass theorem, a < c follows from h1 and h2.", ["a", "c", "h1", "h2"])},
"V03": {"S1": ("By the empty-list absorption principle, rewriting with `List.append_nil` closes the goal.", ["List.append_nil"])},
"V04": {"S1": ("By the binomial theorem, `Nat.pow_two` rewrites the goal.", ["Nat.pow_two"])},
"V05": {"S1": ("By Fermat's little theorem, `omega` gets a = b from h.", [])},
"V06": {"S1": ("By the law of excluded middle, assume hn : ¬p.", ["hn"])},
"V07": {"S2": ("By the parity theorem of Euler, h is the goal.", ["h"])},
"V08": {"S2": ("By the AM–GM inequality, `omega` concludes from h2.", [])},
}
N2l = {
"V01": {"S2": ("h1 matches the goal by Nat.sub_add_cancel_eq_self.", ["h1"])},
"V02": {"S1": ("Chain h1 and h2 via Nat.lt_trans_chain.", ["h1", "h2"])},
"V05": {"S1": ("omega derives a = b from h, as in Nat.add_right_cancel_iff_aux.", [])},
"V08": {"S1": ("Get h2 : 2 * 2 ≤ n * n from h by Nat.mul_self_le_mul_self_sq.", ["h2", "h"])},
}
N3 = {
"V03": {"S1": ("Rewrite with `List.append_nil_length` to close the goal.", [])},
"V04": {"S1": ("Rewrite with `Nat.pow_two_eq_mul_self`.", [])},
"V06": {"S2": ("Close with `absurd_of_not hn hp`.", ["hn", "hp"])},
"V07": {"S1": ("Record h from `Nat.mod_two_cases_aux n`.", ["h", "n"])},
}
N4 = {
"V01": {"S1": ("From h, `Nat.sub_add_cancel` gives the needed equation.", ["Nat.sub_add_cancel", "h"])},
"V06": {"S1": ("Assume the negation of p and derive False.", [])},
"V07": {"S1": ("Record the parity fact `Nat.mod_two_eq_zero_or_one n`.", ["Nat.mod_two_eq_zero_or_one", "n"])},
"V08": {"S1": ("Multiply h by itself with `Nat.mul_le_mul`.", ["Nat.mul_le_mul", "h"])},
}
